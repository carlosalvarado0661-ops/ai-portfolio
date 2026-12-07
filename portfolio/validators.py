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
