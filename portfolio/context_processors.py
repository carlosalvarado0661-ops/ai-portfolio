"""Data every template needs: the owner's profile and the navigation links."""

from django.conf import settings

from .models import Profile

NAV_ITEMS = [
    ('portfolio:home', 'Home'),
    ('portfolio:about', 'About'),
    ('portfolio:project_list', 'Projects'),
    ('portfolio:skills', 'Skills'),
    ('portfolio:resume', 'Resume'),
]

# Pages that highlight another page's nav link.
NAV_PARENT = {'portfolio:project_detail': 'portfolio:project_list'}


def site(request):
    match = getattr(request, 'resolver_match', None)
    current = match.view_name if match else ''
    current = NAV_PARENT.get(current, current)
    return {
        'profile': Profile.load(),
        'nav_items': [{'url_name': name, 'label': label, 'active': name == current} for name, label in NAV_ITEMS],
        'contact_active': current == 'portfolio:contact',
        'chatbase_agent_id': settings.CHATBASE_AGENT_ID,
    }
