"""Checks for files uploaded through the admin (screenshots, headshot, résumé)."""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

MAX_UPLOAD_MB = 5


def _is_new_upload(value):
    # A file saved earlier (a FieldFile with _committed=True) is not re-checked;
    # fresh uploads are, so a missing old file can never block saving the form.
    return not getattr(value, '_committed', False)


def validate_file_size(value):
    if _is_new_upload(value) and value.size > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValidationError(f'Files must be {MAX_UPLOAD_MB} MB or smaller.')


def validate_pdf_signature(value):
    """Reject files that are named .pdf but are not actually PDFs."""
    if not _is_new_upload(value):
        return
    position = value.tell() if hasattr(value, 'tell') else 0
    value.seek(0)
    header = value.read(5)
    value.seek(position)
    if header != b'%PDF-':
        raise ValidationError('This file is not a valid PDF.')


IMAGE_VALIDATORS = [
    FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']),
    validate_file_size,
]

PDF_VALIDATORS = [
    FileExtensionValidator(['pdf']),
    validate_file_size,
    validate_pdf_signature,
]


def validate_workflow_file(value):
    """A published workflow must exist in portfolio/workflows/ and contain nothing private."""
    from . import n8n  # imported here: n8n.py is plain Python, but keep validators import-light

    if value not in n8n.available_files():
        raise ValidationError(
            f'"{value}" is not in portfolio/workflows/. Create it with: manage.py sanitize_workflow <export.json>'
        )
    problems = n8n.find_leaks(n8n.load(value))
    if problems:
        raise ValidationError(f'This workflow still contains private data: {"; ".join(problems[:3])}')
