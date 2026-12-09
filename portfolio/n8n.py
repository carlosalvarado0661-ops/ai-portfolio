"""
n8n workflow files: making exports safe to publish, and reading them for project pages.

An n8n export contains private details: credential IDs, Google Sheets document IDs
and links, webhook IDs, the n8n instance ID and email addresses. The originals stay
in the git-ignored n8n_workflows/ folder. Only a sanitized copy, written by
`python manage.py sanitize_workflow`, goes into portfolio/workflows/ and onto the site.

    sanitize(workflow)       -> (safe copy, list of what was changed)
    find_leaks(workflow)     -> problems that block publishing (empty list = safe)
    load(filename)           -> a published workflow from portfolio/workflows/
    summarize(workflow)      -> facts for the project page sidebar
    describe_nodes(workflow) -> each node with its role, for the text node list
    build_diagram(workflow)  -> boxes and connectors for the static diagram
"""

import copy
import json
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

WORKFLOWS_DIR = Path(__file__).resolve().parent / 'workflows'
FILENAME_RE = re.compile(r'^[a-z0-9][a-z0-9-]*\.json$')

PLACEHOLDER_EMAIL = 'you@example.com'
PLACEHOLDER_DOCUMENT_ID = 'YOUR_SPREADSHEET_ID'
PLACEHOLDER_LINK = '[private link removed]'

# A published workflow keeps only these top-level fields. Everything else (id,
# versionId, meta.instanceId, pinData, active, tags, shared...) is dropped.
KEEP_WORKFLOW_KEYS = ('name', 'nodes', 'connections', 'settings')
KEEP_SETTINGS_KEYS = ('executionOrder',)
DROP_NODE_KEYS = ('credentials', 'webhookId')

# Resource-locator parameters ({"__rl": true, ...}) that point at a private file.
PRIVATE_LOCATORS = {
    'documentId', 'spreadsheetId', 'fileId', 'folderId', 'driveId',
    'calendar', 'base', 'table', 'channelId',
}
SAFE_EMAIL_DOMAINS = {'example.com', 'example.org', 'example.net'}

EMAIL_RE = re.compile(r'[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})')
GOOGLE_LINK_RE = re.compile(r'https?://(?:docs|drive)\.google\.com/[^\s"\'`<>]*')

# Anything matching these in a sanitized file stops it from being published.
FORBIDDEN_KEYS = {'credentials', 'webhookId', 'instanceId', 'cachedResultUrl', 'pinData', 'versionId'}
LEAK_PATTERNS = [
    ('Google Docs or Drive link', re.compile(r'(?:docs|drive)\.google\.com')),
    ('API key', re.compile(r'\bsk-[A-Za-z0-9_-]{16,}')),
    ('bearer token', re.compile(r'Bearer\s+[A-Za-z0-9._~+/=-]{16,}')),
    ('n8n webhook address', re.compile(r'/webhook(?:-test)?/[0-9a-fA-F-]{20,}')),
    ('long secret-like token (e.g. a spreadsheet ID)', re.compile(r'(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{40,}(?![A-Za-z0-9_-])')),
]


# --- Sanitizing -----------------------------------------------------------------


def sanitize(workflow):
    """A copy of an exported workflow that is safe to publish, and the list of changes."""
    if not isinstance(workflow, dict) or not isinstance(workflow.get('nodes'), list):
        raise ValueError('This is not an n8n workflow export (no "nodes" list).')

    changes = []
    dropped = sorted(set(workflow) - set(KEEP_WORKFLOW_KEYS))
    if dropped:
        changes.append(f'Removed workflow fields: {", ".join(dropped)}')

    clean = {key: copy.deepcopy(workflow[key]) for key in KEEP_WORKFLOW_KEYS if key in workflow}
    settings = workflow.get('settings') or {}
    clean['settings'] = {key: settings[key] for key in KEEP_SETTINGS_KEYS if key in settings}
    clean.setdefault('connections', {})

    nodes = []
    for node in clean['nodes']:
        name = node.get('name', '(unnamed node)')
        for key in DROP_NODE_KEYS:
            if key in node:
                del node[key]
                changes.append(f'{name}: removed {key}')
        nodes.append(_clean(node, name, changes))
    clean['nodes'] = nodes
    clean['name'] = _clean(clean.get('name', ''), 'workflow name', changes)
    return clean, changes


def _clean(value, where, changes, key=None):
    if isinstance(value, dict):
        if value.get('__rl'):
            return _clean_locator(value, where, changes, key)
        return {k: _clean(v, where, changes, k) for k, v in value.items()}
    if isinstance(value, list):
        return [_clean(v, where, changes, key) for v in value]
    if isinstance(value, str):
        return _clean_text(value, where, changes, key)
    return value


def _clean_locator(locator, where, changes, key):
    locator = dict(locator)
    if locator.pop('cachedResultUrl', None):
        changes.append(f'{where}: removed the {key} link')
    if key in PRIVATE_LOCATORS:
        locator['mode'] = 'id'
        locator['value'] = PLACEHOLDER_DOCUMENT_ID
        changes.append(f'{where}: replaced the {key} with {PLACEHOLDER_DOCUMENT_ID}')
    elif key == 'sheetName' and locator.get('mode') != 'name':
        # Sheets are selected by a numeric ID ("gid"); the tab name says the same thing.
        locator['mode'] = 'name'
        locator['value'] = locator.get('cachedResultName') or 'Sheet1'  # exact name, spaces included
        changes.append(f'{where}: sheet selected by name ("{locator["value"]}") instead of its ID')
    return {k: _clean(v, where, changes, k) for k, v in locator.items()}


def _clean_text(text, where, changes, key):
    def replace_email(match):
        if match.group(1).lower() in SAFE_EMAIL_DOMAINS:
            return match.group(0)
        changes.append(f'{where}: replaced an email address in {key or "text"}')
        return PLACEHOLDER_EMAIL

    def replace_link(match):
        changes.append(f'{where}: removed a Google link in {key or "text"}')
        return PLACEHOLDER_LINK

    return GOOGLE_LINK_RE.sub(replace_link, EMAIL_RE.sub(replace_email, text))


def find_leaks(workflow):
    """Problems that make a workflow unsafe to publish. An empty list means it is safe."""
    problems = [f'top level: private field "{key}"' for key in sorted(set(workflow) - set(KEEP_WORKFLOW_KEYS))]

    def walk(value, path):
        if isinstance(value, dict):
            for key, item in value.items():
                if key in FORBIDDEN_KEYS:
                    problems.append(f'{path}.{key}: private field')
                walk(item, f'{path}.{key}')
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, f'{path}[{index}]')
        elif isinstance(value, str):
            for match in EMAIL_RE.finditer(value):
                if match.group(1).lower() not in SAFE_EMAIL_DOMAINS:
                    problems.append(f'{path}: email address')
            for label, pattern in LEAK_PATTERNS:
                if pattern.search(value):
                    problems.append(f'{path}: {label}')

    for node in workflow.get('nodes', []):
        walk(node, f'node "{node.get("name", "?")}"')
    walk(workflow.get('connections', {}), 'connections')
    walk(workflow.get('settings', {}), 'settings')
    walk(workflow.get('name', ''), 'name')
    return problems


# --- Reading published workflows ------------------------------------------------


def available_files():
    """File names of the published (sanitized) workflows."""
    if not WORKFLOWS_DIR.is_dir():
        return []
    return sorted(p.name for p in WORKFLOWS_DIR.glob('*.json') if FILENAME_RE.match(p.name))


def path_for(filename):
    if not FILENAME_RE.match(filename or ''):
        raise ValueError(f'Invalid workflow file name: {filename!r}')
    return WORKFLOWS_DIR / filename


def load(filename):
    """A published workflow as a dict (cached until the file changes)."""
    path = path_for(filename)
    return _load_cached(str(path), path.stat().st_mtime)


@lru_cache(maxsize=16)
def _load_cached(path, mtime):
    with open(path, encoding='utf-8') as handle:
        return json.load(handle)


# --- Describing a workflow ------------------------------------------------------

KIND_LABELS = {
    'trigger': 'Trigger',
    'agent': 'AI agent',
    'model': 'Chat model',
    'memory': 'Memory',
    'parser': 'Output parser',
    'tool': 'Agent tool',
    'logic': 'Condition',
    'code': 'Code',
    'action': 'Action',
    'end': 'End',
}
KIND_ICONS = {
    'trigger': 'lightning-charge',
    'agent': 'robot',
    'model': 'cpu',
    'memory': 'database',
    'parser': 'braces',
    'tool': 'tools',
    'logic': 'signpost-split',
    'code': 'code-slash',
    'action': 'gear',
    'end': 'stop-circle',
}
# More specific icons for well-known node types (the part after the last dot).
TYPE_ICONS = {
    'chatTrigger': 'chat-dots',
    'webhook': 'broadcast',
    'googleSheets': 'table',
    'googleSheetsTool': 'table',
    'googleSheetsTrigger': 'table',
    'gmail': 'envelope',
    'httpRequest': 'globe2',
    'httpRequestTool': 'globe2',
    'set': 'pencil-square',
    'respondToWebhook': 'reply',
}
TRIGGER_LABELS = {
    'chatTrigger': 'Chat message',
    'googleSheetsTrigger': 'New Google Sheets row',
    'webhook': 'Webhook (HTTP request)',
    'manualTrigger': 'Manual run',
    'scheduleTrigger': 'Schedule',
    'formTrigger': 'Form submission',
}
SERVICE_NAMES = {
    'lmChatOpenAi': 'OpenAI',
    'googleSheets': 'Google Sheets',
    'googleSheetsTool': 'Google Sheets',
    'googleSheetsTrigger': 'Google Sheets',
    'gmail': 'Gmail',
}
API_NAMES = {'api.adzuna.com': 'Adzuna Jobs API'}
IGNORED_TYPES = {'n8n-nodes-base.stickyNote'}


def short_type(node_type):
    return (node_type or '').rsplit('.', 1)[-1]


def node_kind(node_type):
    t = short_type(node_type)
    if t.endswith('Trigger') or t in ('webhook', 'start'):
        return 'trigger'
    if t == 'agent' or t.startswith('agent'):
        return 'agent'
    if t.startswith('lmChat') or t.startswith('lm'):
        return 'model'
    if t.startswith('memory'):
        return 'memory'
    if t.startswith('outputParser'):
        return 'parser'
    if t.endswith('Tool') or t.startswith('tool'):
        return 'tool'
    if t in ('if', 'switch', 'filter', 'merge'):
        return 'logic'
    if t in ('code', 'function', 'functionItem'):
        return 'code'
    if t == 'noOp':
        return 'end'
    return 'action'


def node_icon(node_type):
    return TYPE_ICONS.get(short_type(node_type)) or KIND_ICONS[node_kind(node_type)]


def _nodes(workflow):
    return [n for n in workflow.get('nodes', []) if n.get('type') not in IGNORED_TYPES]


def _model_name(node):
    model = (node.get('parameters') or {}).get('model')
    if isinstance(model, dict):
        model = model.get('value')
    return model if isinstance(model, str) and model and not model.startswith('=') else ''


def _api_name(node):
    url = (node.get('parameters') or {}).get('url') or ''
    host = urlparse(url).hostname if isinstance(url, str) and url.startswith('http') else ''
    return API_NAMES.get(host, host) if host else ''


def summarize(workflow):
    """Facts read from the workflow itself, for the project page sidebar."""
    nodes = _nodes(workflow)
    trigger = next((n for n in nodes if node_kind(n.get('type')) == 'trigger'), None)
    services = []
    for node in nodes:
        t = short_type(node.get('type'))
        name = SERVICE_NAMES.get(t) or (_api_name(node) if t.startswith('httpRequest') else '')
        if name and name not in services:
            services.append(name)
    return {
        'node_count': len(nodes),
        'trigger': TRIGGER_LABELS.get(short_type(trigger.get('type')), trigger.get('name')) if trigger else '',
        'agent_count': sum(1 for n in nodes if node_kind(n.get('type')) == 'agent'),
        'models': sorted({m for m in (_model_name(n) for n in nodes) if m}),
        'services': services,
    }


def _parents(workflow):
    """{sub-node name: name of the node it plugs into} for AI connections (model, tools...)."""
    parents = {}
    for source, outputs in (workflow.get('connections') or {}).items():
        for connection_type, branches in outputs.items():
            if connection_type == 'main':
                continue
            for branch in branches or []:
                for link in branch or []:
                    parents.setdefault(source, link.get('node'))
    return parents


def describe_nodes(workflow):
    """Each node in reading order (main path left to right, sub-nodes after their agent)."""
    nodes = _nodes(workflow)
    parents = _parents(workflow)
    main = sorted((n for n in nodes if n['name'] not in parents), key=lambda n: tuple(n.get('position', (0, 0))))
    ordered = []
    for node in main:
        ordered.append({'name': node['name'], 'kind': KIND_LABELS[node_kind(node.get('type'))], 'parent': ''})
        for sub in sorted((n for n in nodes if parents.get(n['name']) == node['name']),
                          key=lambda n: tuple(n.get('position', (0, 0)))):
            ordered.append({'name': sub['name'], 'kind': KIND_LABELS[node_kind(sub.get('type'))], 'parent': node['name']})
    return ordered


# --- Static diagram (fallback when the interactive viewer cannot load) ------------

SCALE_X, SCALE_Y = 0.8, 1.0          # n8n canvas units -> pixels
MAIN_SIZE = 72                        # square main node
AGENT_W, AGENT_H = 210, 72            # AI agent node
SUB_SIZE = 56                         # round sub-node (model, memory, tool, parser)
SUB_GAP = 136                         # distance between sub-nodes under one agent
SUB_DROP = 140                        # how far below its agent a sub-node row sits
LABEL_W, LABEL_H = 120, 44            # caption under main nodes and sub-nodes
PAD = 28


def build_diagram(workflow):
    """Positions for a static picture of the workflow, laid out like the n8n canvas.

    Main nodes keep their position from the n8n editor. Sub-nodes (model, memory,
    tools, parser) are lined up under the agent they belong to, so their labels
    never overlap.
    """
    nodes = _nodes(workflow)
    parents = _parents(workflow)
    boxes = {}

    for node in nodes:
        if node['name'] in parents:
            continue
        x, y = (node.get('position') or (0, 0))[:2]
        kind = node_kind(node.get('type'))
        w, h = (AGENT_W, AGENT_H) if kind == 'agent' else (MAIN_SIZE, MAIN_SIZE)
        cx, cy = x * SCALE_X + 50, y * SCALE_Y + 50
        boxes[node['name']] = _box(node, kind, cx, cy, w, h, shape='agent' if kind == 'agent' else 'main')

    for parent_name in {p for p in parents.values() if p in boxes}:
        parent = boxes[parent_name]
        subs = sorted((n for n in nodes if parents.get(n['name']) == parent_name),
                      key=lambda n: tuple(n.get('position', (0, 0))))
        first = parent['cx'] - SUB_GAP * (len(subs) - 1) / 2
        for i, sub in enumerate(subs):
            boxes[sub['name']] = _box(sub, node_kind(sub.get('type')), first + i * SUB_GAP,
                                      parent['cy'] + SUB_DROP, SUB_SIZE, SUB_SIZE, shape='sub')

    if not boxes:
        return {'width': 0, 'height': 0, 'nodes': [], 'edges': []}

    # Shift everything so the top-left corner (labels included) sits at PAD.
    min_x = min(min(b['left'], b['cx'] - LABEL_W / 2) for b in boxes.values())
    min_y = min(b['top'] for b in boxes.values())
    dx, dy = PAD - min_x, PAD - min_y
    for b in boxes.values():
        b['cx'] += dx
        b['cy'] += dy
        b['left'] += dx
        b['top'] += dy

    edges = []
    for source, outputs in (workflow.get('connections') or {}).items():
        if source not in boxes:
            continue
        for connection_type, branches in outputs.items():
            for index, branch in enumerate(branches or []):
                for link in branch or []:
                    target = boxes.get(link.get('node'))
                    if target:
                        edges.append(_edge(boxes[source], target, connection_type, index, len(branches)))

    width = max(max(b['left'] + b['width'], b['cx'] + LABEL_W / 2) for b in boxes.values()) + PAD
    height = max(b['top'] + b['height'] + (0 if b['shape'] == 'agent' else LABEL_H) for b in boxes.values()) + PAD
    return {
        'width': round(width),
        'height': round(height),
        'nodes': [_rounded(b) for b in boxes.values()],
        'edges': edges,
    }


def _box(node, kind, cx, cy, w, h, shape):
    return {
        'name': node['name'], 'kind': kind, 'kind_label': KIND_LABELS[kind], 'icon': node_icon(node.get('type')),
        'shape': shape, 'cx': cx, 'cy': cy, 'width': w, 'height': h, 'left': cx - w / 2, 'top': cy - h / 2,
        'label_left': cx - LABEL_W / 2, 'label_width': LABEL_W,
    }


def _rounded(box):
    box = dict(box)
    box['label_left'] = round(box['cx'] - LABEL_W / 2)
    for key in ('cx', 'cy', 'left', 'top'):
        box[key] = round(box[key])
    box['label_top'] = box['top'] + box['height'] + 6
    return box


def _edge(source, target, connection_type, index, branch_count):
    if connection_type != 'main':
        # Sub-node (below) plugs into its agent (above): dashed, bottom to top.
        x1, y1 = source['cx'], source['top']
        x2 = min(max(source['cx'], target['left'] + 16), target['left'] + target['width'] - 16)
        y2 = target['top'] + target['height']
        mid = (y1 + y2) / 2
        return {'d': f'M{x1:.0f},{y1:.0f} C{x1:.0f},{mid:.0f} {x2:.0f},{mid:.0f} {x2:.0f},{y2:.0f}',
                'dashed': True, 'label': '', 'lx': 0, 'ly': 0}

    # Main connection: right side of the source to the left side of the target.
    spread = (index - (branch_count - 1) / 2) * 18 if branch_count > 1 else 0
    x1, y1 = source['left'] + source['width'], source['cy'] + spread
    x2, y2 = target['left'], target['cy']
    bend = max(40, abs(x2 - x1) / 2)
    label = ''
    if source['kind'] == 'logic' and branch_count == 2:  # If node: output 0 is true, 1 is false
        label = 'true' if index == 0 else 'false'
    return {'d': f'M{x1:.0f},{y1:.0f} C{x1 + bend:.0f},{y1:.0f} {x2 - bend:.0f},{y2:.0f} {x2:.0f},{y2:.0f}',
            'dashed': False, 'label': label, 'lx': round(x1 + 8), 'ly': round(y1 - 6)}
