"""Create the table behind Django's database cache (settings.CACHES).

The rate limits for the contact form and the live n8n demo are kept in the cache.
A database cache is shared by every gunicorn worker, so a visitor's count is the
same whichever worker answers. Running this from a migration means `migrate`
(start.sh on Render, or locally) is the only command ever needed.
"""

from django.core.management import call_command
from django.db import migrations


def create_cache_table(apps, schema_editor):
    call_command('createcachetable', database=schema_editor.connection.alias, verbosity=0)


class Migration(migrations.Migration):

    dependencies = [
        ('portfolio', '0002_workflow_showcase'),
    ]

    operations = [
        migrations.RunPython(create_cache_table, migrations.RunPython.noop),
    ]
