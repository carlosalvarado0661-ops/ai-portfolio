"""
python manage.py seed_portfolio

Creates the portfolio's starting content. Safe to run any number of times
(start.sh runs it on every deploy) because it never overwrites your edits:

  * The six required course projects are created if missing. An existing project is
    left exactly as it is, even after its title or slug was changed (projects are
    matched on a hidden seed_key). They are required by the assignment, so a deleted
    one comes back on the next deploy: unpublish a project instead of deleting it.
  * Four professional / independent projects are created as unpublished drafts
    (visitors never see them) for Carlos to complete and publish.
  * The Profile is filled in only while all of its "about" texts are still blank.
  * Skills and timeline entries are created only while those tables are empty, so
    deleting a suggested skill does not bring it back.

The content itself lives in portfolio/seed_data.py.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from portfolio import seed_data
from portfolio.models import Experience, Profile, Project, Skill, SkillCategory


class Command(BaseCommand):
    help = "Create the portfolio's starting content without overwriting existing edits."

    @transaction.atomic
    def handle(self, *args, **options):
        projects = self.seed_projects(seed_data.COURSE_PROJECTS)
        projects += self.seed_projects(seed_data.DRAFT_PROJECTS, published=False)
        profile_fields = self.seed_profile()
        skills = self.seed_skills()
        experience = self.seed_experience()

        self.stdout.write(self.style.SUCCESS(
            f'Seed complete: {projects} project(s) created, {profile_fields} profile field(s) filled, '
            f'{skills} skill(s) created, {experience} timeline entr{"y" if experience == 1 else "ies"} created.'
        ))

    def seed_projects(self, projects, *, published=True, needs_review=True):
        created = 0
        for data in projects:
            data = dict(data)
            key = data['slug']
            if Project.objects.filter(seed_key=key).exists():
                continue
            if Project.objects.filter(slug=key).exists():
                # Made by hand (or before seed_key existed): adopt it, change nothing else.
                Project.objects.filter(slug=key).update(seed_key=key)
                continue
            data.setdefault('project_type', Project.ProjectType.COURSE)
            data.setdefault('is_published', published)
            data.setdefault('needs_review', needs_review)
            Project.objects.create(seed_key=key, **data)
            created += 1
        return created

    def seed_profile(self):
        profile = Profile.load()
        # Once any "about" text has been written, the profile belongs to its owner.
        about_fields = [f for f in seed_data.PROFILE if f not in seed_data.PROFILE_IDENTITY_FIELDS]
        if any(getattr(profile, field) for field in about_fields):
            return 0
        filled = [field for field in seed_data.PROFILE if not getattr(profile, field)]
        for field in filled:
            setattr(profile, field, seed_data.PROFILE[field])
        if filled:
            profile.save()
        return len(filled)

    def seed_skills(self):
        if SkillCategory.objects.exists() or Skill.objects.exists():
            return 0
        projects = {p.slug: p for p in Project.objects.all()}
        created = 0
        for order, group in enumerate(seed_data.SKILL_CATEGORIES, start=1):
            category = SkillCategory.objects.create(
                name=group['name'], slug=group['slug'], icon=group['icon'],
                description=group['description'], order=order,
            )
            for skill_order, (name, project_slugs) in enumerate(group['skills'], start=1):
                skill = Skill.objects.create(category=category, name=name, order=skill_order)
                skill.projects.set([projects[s] for s in project_slugs if s in projects])
                created += 1
        return created

    def seed_experience(self):
        if Experience.objects.exists():
            return 0
        Experience.objects.bulk_create(Experience(**entry) for entry in seed_data.EXPERIENCE)
        return len(seed_data.EXPERIENCE)
