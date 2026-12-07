from django import template

from ..models import is_placeholder, split_lines

register = template.Library()


@register.filter
def placeholder(text):
    """True when a field still holds seeded "[Placeholder ...]" text."""
    return is_placeholder(text)


@register.filter
def lines(text):
    """Split a text field into bullet points, one per line."""
    return split_lines(text)
