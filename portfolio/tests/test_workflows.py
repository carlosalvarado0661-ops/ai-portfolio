"""n8n workflows: sanitizing, published files, project pages, downloads and the admin."""

import json
import tempfile
from io import StringIO
from pathlib import Path
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from portfolio import n8n
from portfolio.models import Project, WorkflowShowcase

PRIVATE_EMAIL = 'someone.private@gmail.com'
SHEET_ID = '1TestSheetAbCdEfGhIjKlMnOpQrStUvWxYz012345-_'


def private_export():
    """A small export shaped like the real ones, full of private details."""
    return {
        'name': 'Test Flow',
        'id': 'TestWorkflow0001',
        'versionId': '00000000-1111-4222-8333-444444444444',
        'active': True,
        'pinData': {},
        'meta': {'instanceId': '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef'},
        'settings': {'executionOrder': 'v1', 'callerPolicy': 'workflowsFromSameOwner'},
        'nodes': [
            {
                'name': 'Sheet Trigger', 'type': 'n8n-nodes-base.googleSheetsTrigger', 'position': [0, 0],
                'parameters': {
                    'documentId': {
                        '__rl': True, 'value': SHEET_ID, 'mode': 'list', 'cachedResultName': 'Customers',
                        'cachedResultUrl': f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit',
                    },
                    'sheetName': {
                        '__rl': True, 'value': 123456789, 'mode': 'list', 'cachedResultName': 'Responses ',
                        'cachedResultUrl': f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit#gid=123456789',
                    },
                },
                'credentials': {'googleSheetsTriggerOAuth2Api': {'id': 'TestCredSheet001', 'name': 'Sheets'}},
            },
            {
                'name': 'Agent', 'type': '@n8n/n8n-nodes-langchain.agent', 'position': [300, 0],
                'parameters': {'text': f'See https://drive.google.com/file/d/{SHEET_ID} and write to {PRIVATE_EMAIL}'},
            },
            {
                'name': 'Model', 'type': '@n8n/n8n-nodes-langchain.lmChatOpenAi', 'position': [300, 200],
                'parameters': {'model': {'__rl': True, 'value': 'gpt-4o-mini', 'mode': 'list'}},
                'credentials': {'openAiApi': {'id': 'TestCredOpenAI01', 'name': 'OpenAI account'}},
            },
            {
                'name': 'Email', 'type': 'n8n-nodes-base.gmail', 'position': [600, 0], 'webhookId': 'abc-123',
                'parameters': {'sendTo': PRIVATE_EMAIL, 'message': 'Reply to test@example.com'},
            },
        ],
        'connections': {
            'Sheet Trigger': {'main': [[{'node': 'Agent', 'type': 'main', 'index': 0}]]},
            'Model': {'ai_languageModel': [[{'node': 'Agent', 'type': 'ai_languageModel', 'index': 0}]]},
            'Agent': {'main': [[{'node': 'Email', 'type': 'main', 'index': 0}]]},
        },
    }


class SanitizerTests(SimpleTestCase):
    def test_original_export_is_flagged(self):
        problems = n8n.find_leaks(private_export())
        self.assertTrue(any('email' in p for p in problems))
        self.assertTrue(any('credentials' in p for p in problems))
        self.assertTrue(any('Google' in p for p in problems))

    def test_sanitized_copy_has_nothing_private(self):
        clean, changes = n8n.sanitize(private_export())
        self.assertEqual(n8n.find_leaks(clean), [])
        text = json.dumps(clean)
        for secret in (PRIVATE_EMAIL, SHEET_ID, 'TestCredSheet001', 'TestCredOpenAI01', 'abc-123',
                       'instanceId', 'versionId', 'TestWorkflow0001', 'docs.google.com', 'drive.google.com'):
            self.assertNotIn(secret, text)
        self.assertEqual(set(clean), {'name', 'nodes', 'connections', 'settings'})
        self.assertEqual(clean['settings'], {'executionOrder': 'v1'})
        self.assertTrue(changes)

    def test_workflow_logic_is_kept(self):
        original = private_export()
        clean, _ = n8n.sanitize(original)
        self.assertEqual(clean['connections'], original['connections'])
        self.assertEqual([n['name'] for n in clean['nodes']], [n['name'] for n in original['nodes']])
        nodes = {n['name']: n for n in clean['nodes']}
        self.assertEqual(nodes['Model']['parameters']['model']['value'], 'gpt-4o-mini')
        document = nodes['Sheet Trigger']['parameters']['documentId']
        self.assertEqual((document['mode'], document['value']), ('id', n8n.PLACEHOLDER_DOCUMENT_ID))
        sheet = nodes['Sheet Trigger']['parameters']['sheetName']
        self.assertEqual((sheet['mode'], sheet['value']), ('name', 'Responses '))  # exact tab name
        self.assertEqual(nodes['Email']['parameters']['sendTo'], n8n.PLACEHOLDER_EMAIL)
        self.assertIn('test@example.com', nodes['Email']['parameters']['message'])  # example addresses are fine

    def test_leak_patterns(self):
        for text in ('key sk-abcdefghijklmnopqrstuvwxyz', 'Authorization: Bearer abcdefghijklmnopqrstuv',
                     'https://x.app.n8n.cloud/webhook/11111111-2222-4333-8444-555555555555', SHEET_ID):
            with self.subTest(text=text):
                self.assertTrue(n8n.find_leaks({'name': 'x', 'nodes': [{'name': 'n', 'parameters': {'t': text}}]}))

    def test_rejects_files_that_are_not_workflows(self):
        with self.assertRaises(ValueError):
            n8n.sanitize({'hello': 'world'})

    def test_published_workflows_contain_nothing_private(self):
        files = n8n.available_files()
        self.assertIn('job-search-agent.json', files)
        self.assertIn('ace-handy-man-services.json', files)
        for name in files:
            with self.subTest(file=name):
                self.assertEqual(n8n.find_leaks(n8n.load(name)), [])
                text = n8n.path_for(name).read_text(encoding='utf-8').lower()
                for marker in ('@gmail.com', 'docs.google.com', '"credentials"', '"webhookid"', 'instanceid'):
                    self.assertNotIn(marker, text)

    def test_file_names_cannot_escape_the_folder(self):
        for bad in ('../settings.json', 'x.py', '', 'Job Search.json'):
            with self.subTest(name=bad), self.assertRaises(ValueError):
                n8n.path_for(bad)


class SanitizeCommandTests(SimpleTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        patcher = mock.patch.object(n8n, 'WORKFLOWS_DIR', self.folder / 'public')
        patcher.start()
        self.addCleanup(patcher.stop)

    def export(self, data):
        path = self.folder / 'export.json'
        path.write_text(json.dumps(data), encoding='utf-8')
        return str(path)

    def test_writes_a_sanitized_copy(self):
        out = StringIO()
        call_command('sanitize_workflow', self.export(private_export()), '--slug', 'test-flow', stdout=out)
        written = json.loads((self.folder / 'public' / 'test-flow.json').read_text(encoding='utf-8'))
        self.assertEqual(n8n.find_leaks(written), [])
        self.assertIn('removed credentials', out.getvalue())

    def test_dry_run_writes_nothing(self):
        call_command('sanitize_workflow', self.export(private_export()), '--slug', 'x', '--dry-run', stdout=StringIO())
        self.assertFalse((self.folder / 'public' / 'x.json').exists())

    def test_refuses_when_private_data_remains(self):
        data = private_export()
        data['nodes'][1]['parameters']['text'] = 'const key = "sk-abcdefghijklmnopqrstuvwxyz123456";'
        with self.assertRaisesMessage(CommandError, 'Not published'):
            call_command('sanitize_workflow', self.export(data), '--slug', 'leaky', stdout=StringIO())
        self.assertFalse((self.folder / 'public' / 'leaky.json').exists())

    def test_missing_file(self):
        with self.assertRaisesMessage(CommandError, 'File not found'):
            call_command('sanitize_workflow', str(self.folder / 'nope.json'), stdout=StringIO())


class DescribeWorkflowTests(SimpleTestCase):
    def test_job_search_summary(self):
        summary = n8n.summarize(n8n.load('job-search-agent.json'))
        self.assertEqual(summary['node_count'], 10)
        self.assertEqual(summary['trigger'], 'Chat message')
        self.assertEqual(summary['agent_count'], 1)
        self.assertEqual(summary['models'], ['gpt-4o-mini'])
        self.assertEqual(summary['services'], ['OpenAI', 'Adzuna Jobs API', 'Google Sheets'])

    def test_ace_summary(self):
        summary = n8n.summarize(n8n.load('ace-handy-man-services.json'))
        self.assertEqual((summary['node_count'], summary['agent_count']), (23, 4))
        self.assertEqual(summary['trigger'], 'New Google Sheets row')
        self.assertEqual(summary['services'], ['Google Sheets', 'OpenAI', 'Gmail'])

    def test_node_list_puts_sub_nodes_under_their_agent(self):
        nodes = n8n.describe_nodes(n8n.load('job-search-agent.json'))
        self.assertEqual(len(nodes), 10)
        self.assertEqual(nodes[0]['name'], 'When chat message received')
        agent_index = next(i for i, n in enumerate(nodes) if n['name'] == 'AI Agent')
        subs = [n['name'] for n in nodes if n['parent'] == 'AI Agent']
        self.assertEqual(len(subs), 4)
        self.assertEqual([n['name'] for n in nodes[agent_index + 1:agent_index + 5]], subs)

    def test_diagrams_have_every_node_and_no_overlaps(self):
        for name in n8n.available_files():
            workflow = n8n.load(name)
            diagram = n8n.build_diagram(workflow)
            with self.subTest(file=name):
                self.assertEqual(len(diagram['nodes']), n8n.summarize(workflow)['node_count'])
                links = sum(len(link) for outputs in workflow['connections'].values()
                            for branches in outputs.values() for link in branches)
                self.assertEqual(len(diagram['edges']), links)
                # Node boxes and captions never cover each other.
                areas = []
                for node in diagram['nodes']:
                    areas.append((node['left'], node['top'], node['left'] + node['width'], node['top'] + node['height']))
                    if node['shape'] != 'agent':
                        areas.append((node['label_left'], node['label_top'],
                                      node['label_left'] + node['label_width'], node['label_top'] + 30))
                for i, a in enumerate(areas):
                    for b in areas[i + 1:]:
                        overlap = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
                        self.assertFalse(overlap, f'{a} overlaps {b}')
                for node in diagram['nodes']:
                    self.assertGreaterEqual(min(node['left'], node['top'], node['label_left']), 0)
                    self.assertLessEqual(node['label_left'] + node['label_width'], diagram['width'])


class DemoWorkflowFileTests(SimpleTestCase):
    """docs/n8n/job-search-demo-workflow.json is imported into n8n Cloud for the live demo."""

    def setUp(self):
        path = Path(__file__).resolve().parents[2] / 'docs' / 'n8n' / 'job-search-demo-workflow.json'
        self.workflow = json.loads(path.read_text(encoding='utf-8'))
        self.nodes = {node['name']: node for node in self.workflow['nodes']}

    def test_has_nothing_private(self):
        self.assertEqual(n8n.find_leaks(self.workflow), [])
        for node in self.workflow['nodes']:
            self.assertNotIn('credentials', node)
            self.assertNotIn('webhookId', node)

    def test_webhook_requires_the_secret_header_and_answers_through_a_response_node(self):
        webhook = self.nodes['Portfolio Webhook']['parameters']
        self.assertEqual(webhook['httpMethod'], 'POST')
        self.assertEqual(webhook['authentication'], 'headerAuth')
        self.assertEqual(webhook['responseMode'], 'responseNode')
        self.assertEqual(self.workflow['connections']['AI Agent']['main'][0][0]['node'], 'Respond to Portfolio')

    def test_cannot_touch_spreadsheets_and_does_not_store_visitor_messages(self):
        types = {node['type'] for node in self.workflow['nodes']}
        self.assertFalse(any('googleSheets' in t for t in types))
        self.assertEqual(self.workflow['settings']['saveDataSuccessExecution'], 'none')

    def test_agent_reads_what_the_site_sends(self):
        # job_search_demo.ask_agent posts {"sessionId": ..., "message": ...}
        agent = self.nodes['AI Agent']['parameters']
        self.assertEqual(agent['text'], '={{ $json.body.message }}')
        self.assertIn('body.sessionId', self.nodes['Simple Memory']['parameters']['sessionKey'])
        self.assertFalse(agent['options']['returnIntermediateSteps'])
        self.assertTrue(agent['options']['systemMessage'].startswith('SCOPE:'))


def seed():
    call_command('seed_portfolio', stdout=StringIO())


class WorkflowPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.staff = get_user_model().objects.create_user('owner', password='pw-12345', is_staff=True)

    def detail(self, slug):
        return self.client.get(reverse('portfolio:project_detail', args=[slug]))

    def test_job_search_page_shows_workflow_and_demo(self):
        response = self.detail('n8n-agent-workflow')
        for text in ('Workflow Architecture', 'Technical Explanation', 'Live Demo', 'data-wf-viewer',
                     'id="wf-data-n8n-agent-workflow"', 'data-demo-chat', 'Demonstration mode',
                     'Try the live demo', 'Download sanitized n8n workflow', 'n8n · 10 nodes · 1 AI agent',
                     'Adzuna Jobs API', 'workflow-viewer.js', 'job-search-demo.js',
                     'sha384-aFom9fiO8R2aGLz5XooQK70H33kayU/NpPVVA0OayjMc7Qg+gePQOJOEINwGSx1q'):
            self.assertContains(response, text)
        titles = [s['title'] for s in response.context['sections']]
        self.assertEqual(titles[:6], ['Business Problem', 'Solution Overview', 'Tools Used',
                                      'Workflow Architecture', 'Technical Explanation', 'Live Demo'])
        self.assertEqual(len(titles), 13)  # the ten required sections plus three workflow sections

    @override_settings(N8N_JOB_SEARCH_WEBHOOK_URL='https://example.app.n8n.cloud/webhook/private-path-123',
                       N8N_DEMO_SECRET='s3cret-value-456')
    def test_live_mode_never_puts_the_webhook_or_secret_on_the_page(self):
        response = self.detail('n8n-agent-workflow')
        self.assertContains(response, 'Live · n8n + Adzuna')
        self.assertNotContains(response, 'Demonstration mode')
        self.assertNotContains(response, 'private-path-123')
        self.assertNotContains(response, 'example.app.n8n.cloud')
        self.assertNotContains(response, 's3cret-value-456')

    def test_ace_page_has_viewer_but_no_live_demo(self):
        response = self.detail('ace-handy-man-services')
        self.assertContains(response, 'data-wf-viewer')
        self.assertContains(response, 'n8n · 23 nodes · 4 AI agents')
        self.assertNotContains(response, 'data-demo-chat')
        self.assertNotContains(response, 'Try the live demo')

    def test_other_projects_are_unchanged(self):
        response = self.detail('langchain-agent')
        self.assertIsNone(response.context['workflow'])
        self.assertEqual(len(response.context['sections']), 10)
        self.assertNotContains(response, 'data-wf-viewer')
        self.assertNotContains(response, 'workflow-viewer.js')

    def test_missing_workflow_file_does_not_break_the_page(self):
        WorkflowShowcase.objects.filter(project__slug='ace-handy-man-services').update(workflow_file='gone.json')
        with self.assertLogs('portfolio.workflow_views', 'ERROR'):
            response = self.detail('ace-handy-man-services')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-wf-viewer')

    def test_download_is_sanitized_json(self):
        response = self.client.get(reverse('portfolio:workflow_download', args=['n8n-agent-workflow']))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json; charset=utf-8')
        self.assertIn('attachment', response['Content-Disposition'])
        self.assertIn('n8n-agent-workflow-n8n-workflow.json', response['Content-Disposition'])
        data = json.loads(response.content)
        self.assertEqual(n8n.find_leaks(data), [])
        self.assertEqual(len(data['nodes']), 10)

    def test_download_can_be_switched_off(self):
        WorkflowShowcase.objects.filter(project__slug='n8n-agent-workflow').update(allow_download=False)
        url = reverse('portfolio:workflow_download', args=['n8n-agent-workflow'])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertNotContains(self.detail('n8n-agent-workflow'), 'Download sanitized n8n workflow')

    def test_projects_without_workflow_have_no_workflow_urls(self):
        for name in ('workflow_download', 'workflow_page'):
            with self.subTest(view=name):
                url = reverse(f'portfolio:{name}', args=['langchain-agent'])
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_draft_workflow_is_hidden_from_visitors(self):
        Project.objects.filter(slug='ace-handy-man-services').update(is_published=False)
        for name in ('workflow_download', 'workflow_page'):
            url = reverse(f'portfolio:{name}', args=['ace-handy-man-services'])
            self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('portfolio:workflow_page', args=['ace-handy-man-services'])).status_code, 200)

    def test_full_page_viewer(self):
        response = self.client.get(reverse('portfolio:workflow_page', args=['ace-handy-man-services']))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-wf-viewer')
        self.assertContains(response, 'Back to the case study')
        self.assertContains(response, '<meta name="robots" content="noindex">', html=True)
        self.assertNotContains(response, 'navbar')

    def test_fallback_screenshot_replaces_generated_diagram(self):
        showcase = WorkflowShowcase.objects.get(project__slug='ace-handy-man-services')
        showcase.fallback_image.name = 'projects/workflows/canvas.png'
        showcase.save()
        response = self.detail('ace-handy-man-services')
        self.assertContains(response, 'projects/workflows/canvas.png')
        self.assertNotContains(response, 'class="wf-diagram"')


class WorkflowAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.admin = get_user_model().objects.create_superuser('admin', 'admin@example.com', 'pw-12345')

    def test_project_admin_shows_workflow_inline_with_file_choices(self):
        self.client.force_login(self.admin)
        project = Project.objects.get(slug='n8n-agent-workflow')
        response = self.client.get(reverse('admin:portfolio_project_change', args=[project.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Workflow showcase (n8n viewer, JSON download and live demo)')
        self.assertContains(response, '<option value="job-search-agent.json" selected>', html=False)
        self.assertContains(response, '<option value="ace-handy-man-services.json">', html=False)

    def test_validator_rejects_unknown_or_private_files(self):
        from django.core.exceptions import ValidationError
        from portfolio.validators import validate_workflow_file
        validate_workflow_file('job-search-agent.json')
        with self.assertRaises(ValidationError):
            validate_workflow_file('missing.json')
        with mock.patch.object(n8n, 'load', return_value=private_export()), self.assertRaises(ValidationError):
            validate_workflow_file('job-search-agent.json')
