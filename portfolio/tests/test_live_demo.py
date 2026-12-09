"""The Job Search Agent chat endpoint: validation, rate limits, demonstration mode and the n8n call."""

import json
import urllib.error
from io import BytesIO, StringIO
from unittest import mock

from django.core.cache import cache
from django.core.management import call_command
from django.test import Client, SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from portfolio import job_search_demo, ratelimit
from portfolio.models import Project

LIVE = {
    'N8N_JOB_SEARCH_WEBHOOK_URL': 'https://example.app.n8n.cloud/webhook/job-search-demo',
    'N8N_DEMO_SECRET': 'test-secret-value',
}


class FakeResponse(BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def agent_answer(**overrides):
    answer = {
        'reply': 'Here are two finance internships in Dallas.',
        'jobs': [
            {
                'id': '5879775725', 'title': 'Financial Analyst Intern', 'company': 'Acme Corp',
                'location': 'Dallas, TX', 'link': 'https://www.adzuna.com/details/5879775725',
                'salary_min': 41600, 'salary_max': '52,000', 'posted': '2026-11-30T08:00:00Z',
                'description': '<strong>Support</strong> the FP&amp;A team with monthly reporting.',
            },
            {
                'id': '2', 'title': 'Treasury Intern', 'company': {'display_name': 'Beta Bank'},
                'location': {'display_name': 'Dallas, Dallas County'}, 'link': 'javascript:alert(1)',
                'salary_min': True, 'salary_max': None, 'posted': 'yesterday', 'description': None,
            },
            {'title': '', 'company': 'No title, so this one is dropped'},
        ],
    }
    answer.update(overrides)
    return answer


class DemoEndpointTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_portfolio', stdout=StringIO())

    def setUp(self):
        cache.clear()
        self.url = reverse('portfolio:demo_chat', args=['n8n-agent-workflow'])
        self.reset_url = reverse('portfolio:demo_reset', args=['n8n-agent-workflow'])

    def ask(self, message='Finance major, internships in Dallas', client=None):
        return (client or self.client).post(self.url, json.dumps({'message': message}), content_type='application/json')

    # --- Demonstration mode (no n8n configured) ---

    def test_demo_mode_returns_labelled_sample_results(self):
        with mock.patch.object(job_search_demo, 'ask_agent') as ask_agent:
            response = self.ask()
        ask_agent.assert_not_called()  # nothing leaves the server
        data = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data['mode'], 'demo')
        self.assertIn('not real job listings', data['reply'])
        self.assertTrue(data['jobs'])
        for job in data['jobs']:
            self.assertTrue(job['sample'])
            self.assertEqual(job['link'], '')
            self.assertIn('Sample Company', job['company'])

    def test_only_post_is_accepted(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_csrf_token_is_required(self):
        response = self.ask(client=Client(enforce_csrf_checks=True))
        self.assertEqual(response.status_code, 403)

    def test_input_validation(self):
        cases = [
            (json.dumps({'message': '   '}), 'application/json', 400),
            (json.dumps({'message': 'x' * 501}), 'application/json', 400),
            (json.dumps({'message': 42}), 'application/json', 400),
            (json.dumps(['not', 'an', 'object']), 'application/json', 400),
            ('{not json', 'application/json', 400),
            ('message=hello', 'application/x-www-form-urlencoded', 415),
            (json.dumps({'message': 'x' * 5000}), 'application/json', 413),
        ]
        for body, content_type, status in cases:
            with self.subTest(body=body[:30], content_type=content_type):
                response = self.client.post(self.url, body, content_type=content_type)
                self.assertEqual(response.status_code, status)
                self.assertFalse(response.json()['ok'])
                self.assertTrue(response.json()['error'])

    def test_projects_without_a_live_demo_have_no_endpoint(self):
        for slug in ('ace-handy-man-services', 'langchain-agent', 'does-not-exist'):
            with self.subTest(slug=slug):
                url = reverse('portfolio:demo_chat', args=[slug])
                response = self.client.post(url, json.dumps({'message': 'hi'}), content_type='application/json')
                self.assertEqual(response.status_code, 404)

    def test_draft_project_demo_is_hidden(self):
        Project.objects.filter(slug='n8n-agent-workflow').update(is_published=False)
        self.assertEqual(self.ask().status_code, 404)

    def test_responses_are_never_cached(self):
        self.assertIn('no-store', self.ask()['Cache-Control'])

    # --- Rate limits and conversation length ---

    @override_settings(DEMO_RATE_PER_HOUR=2)
    def test_rate_limit_per_visitor(self):
        self.assertEqual(self.ask().status_code, 200)
        self.assertEqual(self.ask().status_code, 200)
        response = self.ask()
        self.assertEqual(response.status_code, 429)
        self.assertIn('2 messages per hour', response.json()['error'])
        # Another visitor (different address) is not affected.
        other = self.client.post(self.url, json.dumps({'message': 'hi'}), content_type='application/json',
                                 REMOTE_ADDR='10.0.0.2')
        self.assertEqual(other.status_code, 200)

    @override_settings(DEMO_MAX_TURNS=2, DEMO_RATE_PER_HOUR=50)
    def test_conversation_limit_and_reset(self):
        self.assertEqual(self.ask().json()['turns_left'], 1)
        self.assertEqual(self.ask().json()['turns_left'], 0)
        self.assertEqual(self.ask().status_code, 429)
        reset = self.client.post(self.reset_url)
        self.assertEqual(reset.json(), {'ok': True, 'turns_left': 2})
        self.assertEqual(self.ask().status_code, 200)

    def test_reset_requires_post(self):
        self.assertEqual(self.client.get(self.reset_url).status_code, 405)

    # --- Live mode (n8n configured): the call itself is replaced by a fake ---

    def fake_n8n(self, answer=None, error=None):
        body = json.dumps(answer if answer is not None else agent_answer()).encode()
        side_effect = error or (lambda request, timeout: FakeResponse(body))
        return mock.patch.object(job_search_demo._opener, 'open', side_effect=side_effect)

    @override_settings(**LIVE)
    def test_live_mode_calls_n8n_with_the_secret_and_cleans_the_answer(self):
        with self.fake_n8n() as opened:
            response = self.ask('Finance major,\n internships\x00 in Dallas')
        data = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data['mode'], 'live')

        request = opened.call_args.args[0]
        self.assertEqual(request.full_url, LIVE['N8N_JOB_SEARCH_WEBHOOK_URL'])
        self.assertEqual(request.get_header('X-portfolio-demo-key'), 'test-secret-value')
        sent = json.loads(request.data)
        self.assertEqual(sent['message'], 'Finance major, internships in Dallas')  # control characters removed
        self.assertRegex(sent['sessionId'], r'^[0-9a-f]{32}$')

        self.assertEqual(len(data['jobs']), 2)  # the job without a title is dropped
        first, second = data['jobs']
        self.assertEqual(first['link'], 'https://www.adzuna.com/details/5879775725')
        self.assertEqual((first['salary_min'], first['salary_max']), (41600, 52000))
        self.assertEqual(first['posted'], '2026-11-30')
        self.assertEqual(first['description'], 'Support the FP&A team with monthly reporting.')
        self.assertFalse(first['sample'])
        self.assertEqual(second['link'], '')  # not an https Adzuna link: removed
        self.assertEqual((second['company'], second['location']), ('Beta Bank', 'Dallas, Dallas County'))
        self.assertEqual((second['salary_min'], second['posted'], second['description']), (None, '', ''))

    @override_settings(**LIVE)
    def test_session_id_is_kept_per_conversation_and_changed_by_reset(self):
        with self.fake_n8n() as opened:
            self.ask()
            self.ask()
            self.client.post(self.reset_url)
            self.ask()
        ids = [json.loads(call.args[0].data)['sessionId'] for call in opened.call_args_list]
        self.assertEqual(ids[0], ids[1])
        self.assertNotEqual(ids[1], ids[2])

    @override_settings(**LIVE)
    def test_answer_wrapped_by_n8n_is_accepted(self):
        with self.fake_n8n([{'output': agent_answer(jobs=[])}]):
            data = self.ask().json()
        self.assertEqual(data['reply'], 'Here are two finance internships in Dallas.')
        self.assertEqual(data['jobs'], [])

    @override_settings(**LIVE)
    def test_n8n_failures_become_friendly_errors(self):
        cases = [
            (dict(error=TimeoutError()), 504),
            (dict(error=urllib.error.URLError(TimeoutError())), 504),
            (dict(error=urllib.error.HTTPError(LIVE['N8N_JOB_SEARCH_WEBHOOK_URL'], 500, 'err', {}, None)), 502),
            (dict(error=urllib.error.URLError('connection refused')), 502),
            (dict(answer={'reply': '', 'jobs': []}), 502),
            (dict(answer='just a string'), 502),
        ]
        for kwargs, status in cases:
            cache.clear()
            with self.subTest(case=kwargs), self.fake_n8n(**kwargs), mock.patch.object(job_search_demo, 'logger'):
                response = self.ask()
            self.assertEqual(response.status_code, status)
            self.assertFalse(response.json()['ok'])
            self.assertNotIn('example.app.n8n.cloud', response.json()['error'])

    @override_settings(**LIVE)
    def test_redirects_are_not_followed(self):
        handler = job_search_demo._NoRedirects()
        self.assertIsNone(handler.redirect_request(None, None, 302, 'Found', {}, 'https://evil.example/'))

    @override_settings(DEMO_DAILY_LIMIT=1, **LIVE)
    def test_daily_site_limit_in_live_mode(self):
        with self.fake_n8n():
            self.assertEqual(self.ask().status_code, 200)
            response = self.ask()
        self.assertEqual(response.status_code, 429)
        self.assertIn('daily limit', response.json()['error'])

    @override_settings(N8N_JOB_SEARCH_WEBHOOK_URL='http://example.com/webhook/x', N8N_DEMO_SECRET='s')
    def test_plain_http_webhook_is_refused(self):
        with self.fake_n8n() as opened, self.assertLogs('portfolio.job_search_demo', 'ERROR'):
            response = self.ask()
        opened.assert_not_called()
        self.assertEqual(response.status_code, 503)


class HelperTests(SimpleTestCase):
    def test_is_live_needs_both_settings(self):
        with override_settings(N8N_JOB_SEARCH_WEBHOOK_URL='https://x.example/webhook', N8N_DEMO_SECRET=''):
            self.assertFalse(job_search_demo.is_live())
        with override_settings(**LIVE):
            self.assertTrue(job_search_demo.is_live())

    def test_webhook_url_rules(self):
        self.assertEqual(job_search_demo.webhook_url_problem('https://x.app.n8n.cloud/webhook/a'), '')
        self.assertEqual(job_search_demo.webhook_url_problem('http://localhost:5678/webhook/a'), '')
        self.assertTrue(job_search_demo.webhook_url_problem('http://x.app.n8n.cloud/webhook/a'))
        self.assertTrue(job_search_demo.webhook_url_problem('ftp://x/'))

    def test_adzuna_links_only(self):
        good = ['https://www.adzuna.com/details/1', 'https://adzuna.co.uk/land/ad/2']
        bad = ['http://www.adzuna.com/details/1', 'https://adzuna.com.evil.example/x',
               'https://evil.example/?adzuna.com', 'javascript:alert(1)', 42]
        for link in good:
            self.assertEqual(job_search_demo._adzuna_link(link), link)
        for link in bad:
            self.assertEqual(job_search_demo._adzuna_link(link), '')

    def test_at_most_ten_jobs(self):
        jobs = [{'title': f'Job {i}'} for i in range(25)]
        self.assertEqual(len(job_search_demo.clean_result({'reply': 'ok', 'jobs': jobs})['jobs']), 10)


class RateLimitTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_counts_within_a_window(self):
        self.assertFalse(ratelimit.is_limited('t', 2, 3600))
        ratelimit.count('t', 3600)
        ratelimit.count('t', 3600)
        self.assertTrue(ratelimit.is_limited('t', 2, 3600))
        self.assertFalse(ratelimit.is_limited('other', 2, 3600))

    def test_new_window_starts_fresh(self):
        # Only the window number is faked: the cache's own expiry still uses the real clock.
        with mock.patch('portfolio.ratelimit._window_number', return_value=2):
            ratelimit.count('t', 3600)
            self.assertTrue(ratelimit.is_limited('t', 1, 3600))
        with mock.patch('portfolio.ratelimit._window_number', return_value=3):
            self.assertFalse(ratelimit.is_limited('t', 1, 3600))

    def test_zero_limit_blocks_everything(self):
        self.assertTrue(ratelimit.is_limited('t', 0, 3600))
