"""
Views for projects that show an n8n workflow (see models.WorkflowShowcase).

    workflow_context(project)  data the project page needs: viewer, diagram, facts
    workflow_page              /projects/<slug>/workflow/       full-page viewer
    workflow_download          /projects/<slug>/workflow.json   sanitized export
    demo_chat                  /projects/<slug>/demo/chat/      live Job Search Agent (POST, JSON)
    demo_reset                 /projects/<slug>/demo/reset/     start a new conversation (POST)

Only published projects are served to visitors (staff can preview drafts), the
same rule as the project pages.
"""

import json
import logging
import secrets

from django.conf import settings
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils.http import content_disposition_header
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from . import job_search_demo, n8n, ratelimit
from .models import Project, WorkflowShowcase

logger = logging.getLogger(__name__)

HOUR, DAY = 60 * 60, 24 * 60 * 60
SESSION_KEY = 'job_search_demo'
MAX_BODY_BYTES = 4096


def workflow_context(project):
    """Everything a page needs to show the project's workflow, or None if it has none."""
    showcase = WorkflowShowcase.objects.filter(project=project).first()
    if not showcase:
        return None
    try:
        data = showcase.load()
    except (OSError, ValueError):
        logger.exception('Workflow file %r for project %r could not be read.', showcase.workflow_file, project.slug)
        return None
    return {
        'showcase': showcase,
        'data': data,
        'summary': n8n.summarize(data),
        'nodes': n8n.describe_nodes(data),
        'diagram': n8n.build_diagram(data),
        'demo_live': job_search_demo.is_live(),
        'demo_max_chars': settings.DEMO_MAX_MESSAGE_CHARS,
    }


def _showcase(request, slug):
    project = get_object_or_404(Project.objects.visible_to(request.user), slug=slug)
    showcase = WorkflowShowcase.objects.filter(project=project).first()
    if not showcase:
        raise Http404('This project has no workflow.')
    return project, showcase


def workflow_page(request, slug):
    project, _ = _showcase(request, slug)
    workflow = workflow_context(project)
    if not workflow:
        raise Http404('The workflow file is missing.')
    return render(request, 'portfolio/workflow_page.html', {'project': project, 'workflow': workflow})


def workflow_download(request, slug):
    project, showcase = _showcase(request, slug)
    if not showcase.allow_download:
        raise Http404('Download is not offered for this workflow.')
    try:
        data = showcase.load()
    except (OSError, ValueError):
        raise Http404('The workflow file is missing.')
    if n8n.find_leaks(data):  # last line of defence: never serve a file that looks private
        logger.error('Refused to serve workflow %r: it contains private data.', showcase.workflow_file)
        raise Http404('The workflow file is not available.')
    response = HttpResponse(json.dumps(data, indent=2, ensure_ascii=False), content_type='application/json; charset=utf-8')
    response['Content-Disposition'] = content_disposition_header(True, f'{project.slug}-n8n-workflow.json')
    return response


# --- Live demo ------------------------------------------------------------------


def _demo_showcase(request, slug):
    _, showcase = _showcase(request, slug)
    if showcase.live_demo != WorkflowShowcase.LiveDemo.JOB_SEARCH:
        raise Http404('This project has no live demo.')
    return showcase


def _conversation(request, *, new=False):
    conversation = request.session.get(SESSION_KEY)
    if new or not isinstance(conversation, dict) or 'id' not in conversation:
        conversation = {'id': secrets.token_hex(16), 'turns': 0}
        request.session[SESSION_KEY] = conversation
    return conversation


def _error(message, status):
    return JsonResponse({'ok': False, 'error': message}, status=status)


@never_cache
@require_POST
def demo_chat(request, slug):
    _demo_showcase(request, slug)

    if request.content_type != 'application/json':
        return _error('Send the message as JSON.', 415)
    if len(request.body) > MAX_BODY_BYTES:
        return _error('That message is too long.', 413)
    try:
        payload = json.loads(request.body)
        message = job_search_demo.clean_message(payload.get('message') if isinstance(payload, dict) else None)
    except json.JSONDecodeError:
        return _error('Send the message as JSON.', 400)
    except job_search_demo.DemoError as error:
        return _error(error.message, error.status)

    live = job_search_demo.is_live()
    visitor = f"demo:{request.META.get('REMOTE_ADDR', 'unknown')}"
    if ratelimit.is_limited(visitor, settings.DEMO_RATE_PER_HOUR, HOUR):
        return _error(
            f'You have reached the demo limit of {settings.DEMO_RATE_PER_HOUR} messages per hour. '
            'Please try again later.', 429,
        )
    if live and ratelimit.is_limited('demo:site', settings.DEMO_DAILY_LIMIT, DAY):
        return _error('The live demo has reached its daily limit. Please come back tomorrow.', 429)

    conversation = _conversation(request)
    if conversation['turns'] >= settings.DEMO_MAX_TURNS:
        return _error(
            f'This conversation has reached its limit of {settings.DEMO_MAX_TURNS} messages. '
            'Start a new conversation to keep going.', 429,
        )

    ratelimit.count(visitor, HOUR)
    if live:
        ratelimit.count('demo:site', DAY)
    conversation['turns'] += 1
    request.session.modified = True

    try:
        result = job_search_demo.ask_agent(conversation['id'], message) if live else job_search_demo.sample_result()
    except job_search_demo.DemoError as error:
        return _error(error.message, error.status)

    return JsonResponse({
        'ok': True,
        'mode': 'live' if live else 'demo',
        'reply': result['reply'],
        'jobs': result['jobs'],
        'turns_left': max(settings.DEMO_MAX_TURNS - conversation['turns'], 0),
    })


@never_cache
@require_POST
def demo_reset(request, slug):
    _demo_showcase(request, slug)
    _conversation(request, new=True)
    return JsonResponse({'ok': True, 'turns_left': settings.DEMO_MAX_TURNS})
