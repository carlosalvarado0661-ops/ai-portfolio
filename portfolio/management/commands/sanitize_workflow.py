"""
python manage.py sanitize_workflow "n8n_workflows/Job Search.json" --slug job-search-agent

Makes a public copy of an exported n8n workflow:

  * removes credentials, webhook IDs, the workflow / instance / version IDs and saved test data
  * replaces Google Sheets document IDs and links with placeholders, and selects
    sheets by their tab name instead of their numeric ID
  * replaces email addresses with you@example.com
  * keeps node names, prompts, settings and connections, so the workflow still
    shows (and imports) exactly as it was built

The copy is written to portfolio/workflows/<slug>.json only if a final scan finds
nothing private left. Keep the original export in the git-ignored n8n_workflows/
folder. Then choose the new file for a project in the admin (Project > Workflow).
"""

import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from portfolio import n8n


class Command(BaseCommand):
    help = 'Write a sanitized, publishable copy of an exported n8n workflow to portfolio/workflows/.'

    def add_arguments(self, parser):
        parser.add_argument('source', help='Path to the exported workflow JSON (keep it in n8n_workflows/).')
        parser.add_argument('--slug', help='Name of the public file, e.g. job-search-agent. Default: from the workflow name.')
        parser.add_argument('--dry-run', action='store_true', help='Show what would change without writing a file.')

    def handle(self, *args, **options):
        source = Path(options['source'])
        try:
            original = json.loads(source.read_text(encoding='utf-8'))
            clean, changes = n8n.sanitize(original)
        except FileNotFoundError:
            raise CommandError(f'File not found: {source}')
        except (json.JSONDecodeError, ValueError) as error:
            raise CommandError(f'{source} is not a valid n8n workflow export: {error}')

        slug = slugify(options['slug'] or clean.get('name') or source.stem)
        if not slug:
            raise CommandError('Give the public file a name with --slug.')
        target = n8n.path_for(f'{slug}.json')

        for change in changes:
            self.stdout.write(f'  - {change}')

        problems = n8n.find_leaks(clean)
        if problems:
            details = '\n'.join(f'  - {p}' for p in problems)
            raise CommandError(f'Not published: private data is still present.\n{details}\n'
                               'Remove it in n8n (or extend portfolio/n8n.py) and export again.')

        if options['dry_run']:
            self.stdout.write(self.style.WARNING(f'Dry run: {target} was not written.'))
            return

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(clean, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        summary = n8n.summarize(clean)
        self.stdout.write(self.style.SUCCESS(
            f'Wrote {target.relative_to(Path.cwd()) if target.is_relative_to(Path.cwd()) else target} '
            f'({summary["node_count"]} nodes, {len(changes)} change(s)). '
            'Choose it for a project in the admin: Projects > (project) > Workflow.'
        ))
