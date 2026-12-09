"""
The live Job Search Agent demo, server side.

The visitor's browser only ever talks to Django. Django checks the message, sends
it to the n8n webhook with a secret header, and cleans the agent's answer before
returning it: only known fields, plain text, at most ten jobs, and links only to
Adzuna. The webhook address and secret never leave the server.

Without N8N_JOB_SEARCH_WEBHOOK_URL and N8N_DEMO_SECRET the chat runs in
demonstration mode: it returns clearly labelled sample results and calls nothing.

The n8n side is the demo workflow in docs/n8n/ (see docs/N8N_LIVE_DEMO.md). It
receives {"sessionId": ..., "message": ...} and answers {"reply": ..., "jobs": [...]}.
"""

import html
import json
import logging
import math
import re
import urllib.error
import urllib.request
from datetime import datetime
from urllib.parse import urlparse

from django.conf import settings
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)

MAX_JOBS = 10
MAX_RESPONSE_BYTES = 512 * 1024
CONTROL_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
ADZUNA_HOST = re.compile(r'(^|\.)adzuna\.(com|co\.uk|ca|com\.au|de|fr|in|it|nl|pl|sg|at|be|br|ch|es|mx|nz|za)$')
LOCAL_HOSTS = {'localhost', '127.0.0.1'}

UNAVAILABLE = 'The job search agent is unavailable right now. Please try again in a few minutes.'


class DemoError(Exception):
    """A problem to show the visitor, with the HTTP status to answer with."""

    def __init__(self, message, status=502):
        super().__init__(message)
        self.message = message
        self.status = status


# --- Configuration --------------------------------------------------------------


def is_live():
    """True when the chat is connected to n8n (both the webhook URL and the secret are set)."""
    return bool(settings.N8N_JOB_SEARCH_WEBHOOK_URL and settings.N8N_DEMO_SECRET)


def webhook_url_problem(url):
    """Why a webhook URL cannot be used, or '' when it is fine (HTTPS, or HTTP on this computer)."""
    parts = urlparse(url)
    if parts.scheme == 'https' and parts.hostname:
        return ''
    if parts.scheme == 'http' and parts.hostname in LOCAL_HOSTS:
        return ''
    return 'it must be an https:// address (http:// is allowed only for localhost)'


# --- Visitor input --------------------------------------------------------------


def clean_message(raw):
    """The visitor's message as one line of plain text, or DemoError(400)."""
    if not isinstance(raw, str):
        raise DemoError('Please type a message.', 400)
    text = ' '.join(CONTROL_CHARS.sub(' ', raw).split())
    if not text:
        raise DemoError('Please type a message.', 400)
    if len(text) > settings.DEMO_MAX_MESSAGE_CHARS:
        raise DemoError(f'Please keep your message under {settings.DEMO_MAX_MESSAGE_CHARS} characters.', 400)
    return text


# --- Calling n8n ----------------------------------------------------------------


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect: it would carry the secret header to another address."""

    def redirect_request(self, *args, **kwargs):
        return None


_opener = urllib.request.build_opener(_NoRedirects)


def ask_agent(session_id, message):
    """Send one message to the n8n workflow and return its cleaned answer."""
    url = settings.N8N_JOB_SEARCH_WEBHOOK_URL
    problem = webhook_url_problem(url)
    if problem:
        logger.error('N8N_JOB_SEARCH_WEBHOOK_URL is not usable: %s', problem)
        raise DemoError(UNAVAILABLE, 503)

    request = urllib.request.Request(
        url,
        data=json.dumps({'sessionId': session_id, 'message': message}).encode('utf-8'),
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'portfolio-job-search-demo',
            settings.N8N_DEMO_HEADER: settings.N8N_DEMO_SECRET,
        },
    )
    try:
        with _opener.open(request, timeout=settings.N8N_DEMO_TIMEOUT) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except TimeoutError:
        raise DemoError('The agent took too long to answer. Please try again, or ask for something more specific.', 504)
    except urllib.error.HTTPError as error:
        # The visitor's message is deliberately not logged.
        logger.warning('The n8n demo webhook answered HTTP %s.', error.code)
        raise DemoError(UNAVAILABLE, 502)
    except urllib.error.URLError as error:
        if isinstance(error.reason, TimeoutError):
            raise DemoError('The agent took too long to answer. Please try again, or ask for something more specific.', 504)
        logger.warning('Could not reach the n8n demo webhook: %s', error.reason)
        raise DemoError(UNAVAILABLE, 502)
    except OSError as error:
        logger.warning('Could not reach the n8n demo webhook: %s', error)
        raise DemoError(UNAVAILABLE, 502)

    if len(raw) > MAX_RESPONSE_BYTES:
        logger.warning('The n8n demo webhook sent more than %s bytes.', MAX_RESPONSE_BYTES)
        raise DemoError(UNAVAILABLE, 502)
    try:
        data = json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError):
        logger.warning('The n8n demo webhook did not answer with JSON.')
        raise DemoError(UNAVAILABLE, 502)
    return clean_result(data)


# --- Cleaning the agent's answer ------------------------------------------------


def clean_result(data):
    """{'reply': str, 'jobs': [...]} with only known, plain-text fields."""
    if isinstance(data, list) and data:
        data = data[0]
    if isinstance(data, dict) and isinstance(data.get('output'), dict):
        data = data['output']  # the agent's answer straight from n8n, without unwrapping
    if not isinstance(data, dict):
        logger.warning('The n8n demo webhook answered with an unexpected shape.')
        raise DemoError(UNAVAILABLE, 502)

    raw_jobs = data.get('jobs') if isinstance(data.get('jobs'), list) else []
    jobs = [job for job in (_clean_job(j) for j in raw_jobs[:MAX_JOBS]) if job]
    reply = _text(data.get('reply'), 1500)
    if not reply and not jobs:
        raise DemoError('The agent sent an empty answer. Please try rephrasing your request.', 502)
    return {'reply': reply, 'jobs': jobs}


def _clean_job(job):
    if not isinstance(job, dict):
        return None
    title = _text(job.get('title'), 150)
    if not title:
        return None
    return {
        'id': _text(job.get('id'), 40),
        'title': title,
        'company': _text(_display_name(job.get('company')), 120),
        'location': _text(_display_name(job.get('location')), 120),
        'salary_min': _money(job.get('salary_min')),
        'salary_max': _money(job.get('salary_max')),
        'posted': _date(job.get('posted') or job.get('created')),
        'link': _adzuna_link(job.get('link') or job.get('redirect_url')),
        'description': _text(job.get('description'), 280),
        'sample': False,
    }


def _display_name(value):
    # Adzuna returns {"display_name": "..."} objects; the agent usually flattens them.
    return value.get('display_name') if isinstance(value, dict) else value


def _text(value, limit):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        value = str(value)
    if not isinstance(value, str):
        return ''
    # Plain text: tags removed and entities decoded (the browser inserts it as text, never as HTML).
    text = ' '.join(html.unescape(strip_tags(value)).split())
    return text if len(text) <= limit else text[:limit - 1].rstrip() + '…'


def _money(value):
    if isinstance(value, str):
        try:
            value = float(value.replace(',', '').replace('$', ''))
        except ValueError:
            return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return round(value) if 0 < value < 10_000_000 else None


def _date(value):
    if not isinstance(value, str) or not value.strip():
        return ''
    try:
        return datetime.fromisoformat(value.strip().replace('Z', '+00:00')).date().isoformat()
    except ValueError:
        return ''


def _adzuna_link(value):
    if not isinstance(value, str) or len(value) > 2000:
        return ''
    parts = urlparse(value.strip())
    if parts.scheme == 'https' and parts.hostname and ADZUNA_HOST.search(parts.hostname):
        return value.strip()
    return ''


# --- Demonstration mode ---------------------------------------------------------


def sample_result():
    """Fixed sample answer used until the live agent is connected. Clearly not real data."""
    sample = {'id': '', 'posted': '', 'link': '', 'sample': True,
              'description': 'Sample listing that shows how results are displayed. Not a real job.'}
    return {
        'reply': (
            'Demonstration mode: the live agent is not connected yet, so here are sample results '
            'that show the format. These are not real job listings.'
        ),
        'jobs': [
            {**sample, 'title': 'Business Analyst Intern', 'company': 'Sample Company A',
             'location': 'Dallas, TX', 'salary_min': 40000, 'salary_max': 48000},
            {**sample, 'title': 'Data Analytics Intern', 'company': 'Sample Company B',
             'location': 'Houston, TX', 'salary_min': None, 'salary_max': None},
            {**sample, 'title': 'Junior Financial Analyst', 'company': 'Sample Company C',
             'location': 'Remote', 'salary_min': 55000, 'salary_max': 55000},
        ],
    }
