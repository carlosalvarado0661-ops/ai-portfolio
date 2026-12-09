"""
Views for the public portfolio pages.

Every page reads its content from the database (see models.py), so the site is
updated through the Django admin. Visitors only ever see published projects;
a logged-in staff user also sees drafts, marked as such, to preview them.
"""

import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage, mailers
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from . import ratelimit
from .forms import ContactForm
from .models import Experience, Profile, Project, Skill, SkillCategory
from .workflow_views import workflow_context

logger = logging.getLogger(__name__)


def _categories_with_skills():
    """Skill categories, each with its visible skills and their published projects."""
    visible_skills = Skill.objects.filter(is_visible=True).prefetch_related(
        Prefetch('projects', queryset=Project.objects.published())
    )
    return SkillCategory.objects.prefetch_related(Prefetch('skills', queryset=visible_skills))


def home(request):
    published = Project.objects.published()
    featured = list(published.filter(is_featured=True)[:3]) or list(published[:3])
    context = {
        'featured_projects': featured,
        'skill_categories': _categories_with_skills(),
        'experience_preview': Experience.objects.published().exclude(kind=Experience.Kind.CERTIFICATION)[:3],
    }
    return render(request, 'portfolio/home.html', context)


def about(request):
    entries = Experience.objects.published()
    context = {
        'education': entries.filter(kind=Experience.Kind.EDUCATION),
        'work': entries.filter(kind=Experience.Kind.WORK),
    }
    return render(request, 'portfolio/about.html', context)


def project_list(request):
    projects = Project.objects.visible_to(request.user)

    category = request.GET.get('category', '')
    if category not in Project.Category.values:
        category = ''
    if category:
        projects = projects.filter(category=category)

    course_projects = [p for p in projects if p.is_course_project]
    other_projects = [p for p in projects if not p.is_course_project]

    context = {
        'course_projects': course_projects,
        'other_projects': other_projects,
        'filters': [('', 'All projects')] + list(Project.Category.choices),
        'active_category': category,
    }
    return render(request, 'portfolio/project_list.html', context)


def project_detail(request, slug):
    visible = Project.objects.visible_to(request.user)
    project = get_object_or_404(visible, slug=slug)

    # Previous / next project, in the same order as the Projects page.
    ordered = list(visible.only('slug', 'title', 'display_order'))
    index = next(i for i, p in enumerate(ordered) if p.pk == project.pk)
    previous_project = ordered[index - 1] if index > 0 else None
    next_project = ordered[index + 1] if index + 1 < len(ordered) else None

    # The ten case-study sections, in the order the assignment lists them.
    sections = [
        {'id': 'business-problem', 'title': 'Business Problem', 'kind': 'text', 'text': project.business_problem},
        {'id': 'solution', 'title': 'Solution Overview', 'kind': 'text', 'text': project.solution_overview},
        {'id': 'tools', 'title': 'Tools Used', 'kind': 'tools', 'items': project.tool_list()},
        {'id': 'features', 'title': 'Key Features', 'kind': 'list', 'items': project.feature_list()},
        {'id': 'role', 'title': 'My Role & Contribution', 'kind': 'text', 'text': project.contribution},
        {'id': 'challenge', 'title': 'Biggest Challenge', 'kind': 'text', 'text': project.challenge},
        {'id': 'learned', 'title': 'What I Learned', 'kind': 'text', 'text': project.lessons_learned},
        {'id': 'visuals', 'title': 'Screenshots & Visuals', 'kind': 'visuals'},
        {'id': 'business-value', 'title': 'Business Value', 'kind': 'text', 'text': project.business_value},
        {'id': 'links', 'title': 'GitHub & Demo', 'kind': 'links'},
    ]

    # Projects built in n8n add their workflow right after "Tools Used".
    workflow = workflow_context(project)
    if workflow:
        showcase = workflow['showcase']
        extra = [
            {'id': 'architecture', 'title': 'Workflow Architecture', 'kind': 'workflow', 'text': showcase.architecture},
            {'id': 'technical', 'title': 'Technical Explanation', 'kind': 'text', 'text': showcase.technical_explanation},
        ]
        if showcase.live_demo:
            extra.append({'id': 'live-demo', 'title': 'Live Demo', 'kind': 'demo'})
        sections[3:3] = extra

    context = {
        'project': project,
        'workflow': workflow,
        'sections': sections,
        'images': project.images.all(),
        'skills': project.skills.filter(is_visible=True),
        'previous_project': previous_project,
        'next_project': next_project,
    }
    return render(request, 'portfolio/project_detail.html', context)


def skills(request):
    return render(request, 'portfolio/skills.html', {'skill_categories': _categories_with_skills()})


def resume(request):
    entries = Experience.objects.published()
    context = {
        'education': entries.filter(kind=Experience.Kind.EDUCATION),
        'work': entries.filter(kind=Experience.Kind.WORK),
        'certifications': entries.filter(kind=Experience.Kind.CERTIFICATION),
        'skill_categories': _categories_with_skills(),
        'selected_projects': Project.objects.published().filter(project_type=Project.ProjectType.COURSE),
    }
    return render(request, 'portfolio/resume.html', context)


# --- Contact --------------------------------------------------------------------

RATE_WINDOW_SECONDS = 60 * 60


def _rate_key(request):
    return f"contact:{request.META.get('REMOTE_ADDR', 'unknown')}"


def _is_rate_limited(request):
    return ratelimit.is_limited(_rate_key(request), settings.CONTACT_RATE_LIMIT, RATE_WINDOW_SECONDS)


def _count_submission(request):
    ratelimit.count(_rate_key(request), RATE_WINDOW_SECONDS)


def _notify_owner(message):
    """Email the owner about a new message, if email is configured. Never raises."""
    recipient = settings.CONTACT_NOTIFY_EMAIL or Profile.load().email
    if not recipient or 'default' not in mailers:  # no address, or email not configured
        return
    email = EmailMessage(
        subject=f'[Portfolio] {message.subject}',
        body=f'From: {message.name} <{message.email}>\n\n{message.message}',
        to=[recipient],
        reply_to=[message.email],
    )
    try:
        email.send()
    except Exception:  # the message is already saved; a mail outage must not lose it
        logger.exception('Could not send the contact-form notification email.')


def contact(request):
    form = ContactForm(request.POST or None)

    if request.method == 'POST':
        if _is_rate_limited(request):
            messages.error(request, 'Too many messages were sent from your connection. Please try again later.')
        elif form.is_valid():
            _count_submission(request)
            if not form.is_spam():
                _notify_owner(form.save())
            messages.success(request, 'Thank you — your message was received.')
            return redirect('portfolio:contact')

    return render(request, 'portfolio/contact.html', {'form': form})
