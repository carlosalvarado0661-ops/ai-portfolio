"""
python manage.py seed_portfolio

Creates the portfolio's starting content. Safe to run any number of times
(start.sh runs it on every deploy) because it never overwrites your edits:

  * The five required course projects (the instructor's list) are created if missing.
    An existing project is left exactly as it is, even after its title or slug was
    changed (projects are matched on a hidden seed_key). They are required by the
    assignment, so a deleted one comes back on the next deploy: unpublish a project
    instead of deleting it.
  * Other course projects (the n8n Job Search Agent, Learning Log) are created
    published and listed after the five required ones.
  * Three professional projects are created as unpublished drafts (visitors never
    see them) for Carlos to complete and publish.
  * A field of an existing seeded project gets newer seed text only while it still
    holds exactly what an earlier seed put there (seed_data.PREVIOUS_SEED_VALUES)
    or a standard "[Placeholder ...]" prompt. Text written in the admin is never touched.
  * Real images from portfolio/seed_media/ (live-site screenshots, the ML script's
    charts, the ACE workflow diagram) become a project's cover while it has neither a
    cover image nor alt text, and its screenshots while it has none, so images changed
    in the admin are kept. Carlos's headshot and banner are attached once to empty
    profile fields; one cleared in the admin stays cleared.
  * Projects built in n8n get their workflow (viewer, download, live demo) if they
    have none. A new project is also linked to the existing skills that list it.
  * The Profile is filled in only while all of its "about" texts are still blank.
  * Skills and timeline entries are created only while those tables are empty, so
    deleting a suggested skill does not bring it back.

The content itself lives in portfolio/seed_data.py.
"""

from pathlib import Path

from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.db import transaction

from portfolio import seed_data
from portfolio.models import (
    Experience, Profile, Project, ProjectImage, Skill, SkillCategory, WorkflowShowcase, is_placeholder,
)

SEED_MEDIA_DIR = Path(seed_data.__file__).resolve().parent / 'seed_media'


class Command(BaseCommand):
    help = "Create the portfolio's starting content without overwriting existing edits."

    @transaction.atomic
    def handle(self, *args, **options):
        self.updated_fields = 0
        projects = self.seed_projects(seed_data.COURSE_PROJECTS)
        projects += self.seed_projects(seed_data.ADDITIONAL_COURSE_PROJECTS)
        projects += self.seed_projects(seed_data.DRAFT_PROJECTS, published=False)
        workflows = self.seed_workflows()
        covers = self.seed_covers() + self.seed_screenshots() + self.seed_profile_images()
        profile_fields = self.seed_profile()
        skills = self.seed_skills()
        experience = self.seed_experience()

        self.stdout.write(self.style.SUCCESS(
            f'Seed complete: {projects} project(s) created, {self.updated_fields} untouched project field(s) '
            f'updated, {workflows} workflow(s) added, {covers} image(s) added, {profile_fields} profile field(s) filled, '
            f'{skills} skill(s) created, {experience} timeline entr{"y" if experience == 1 else "ies"} created.'
        ))

    def seed_projects(self, projects, *, published=True, needs_review=True):
        created = 0
        for data in projects:
            data = dict(data)
            key = data['slug']
            existing = Project.objects.filter(seed_key=key).first()
            if existing:
                self.updated_fields += self.update_untouched_fields(existing, data)
                continue
            if Project.objects.filter(slug=key).exists():
                # Made by hand (or before seed_key existed): adopt it, change nothing else.
                Project.objects.filter(slug=key).update(seed_key=key)
                continue
            data.setdefault('project_type', Project.ProjectType.COURSE)
            data.setdefault('is_published', published)
            data.setdefault('needs_review', needs_review)
            project = Project.objects.create(seed_key=key, **data)
            self.link_existing_skills(project)
            created += 1
        return created

    def update_untouched_fields(self, project, data):
        """Give a seeded project newer seed text, but only in fields nobody has edited."""
        previous = seed_data.PREVIOUS_SEED_VALUES.get(project.seed_key, {})
        changed = []
        for field, new_value in data.items():
            if field == 'slug':
                continue
            current = getattr(project, field)
            if current == new_value:
                continue
            was_seeded = field in previous and current == previous[field]
            is_old_placeholder = (
                isinstance(current, str) and current in seed_data.STANDARD_PLACEHOLDERS
                and not is_placeholder(new_value)
            )
            if was_seeded or is_old_placeholder:
                setattr(project, field, new_value)
                changed.append(field)
        if changed:
            project.save(update_fields=changed + ['updated_at'])
        return len(changed)

    def link_existing_skills(self, project):
        """Add a newly created project to the skills that list it (skills are only seeded once)."""
        for group in seed_data.SKILL_CATEGORIES:
            for name, slugs in group['skills']:
                if project.seed_key in slugs:
                    for skill in Skill.objects.filter(name=name, category__slug=group['slug']):
                        skill.projects.add(project)

    def seed_workflows(self):
        created = 0
        for key, data in seed_data.WORKFLOW_SHOWCASES.items():
            project = Project.objects.filter(seed_key=key).first()
            if project and not WorkflowShowcase.objects.filter(project=project).exists():
                WorkflowShowcase.objects.create(project=project, **data)
                created += 1
        return created

    def seed_covers(self):
        added = 0
        for key, (filename, alt) in seed_data.COVER_IMAGES.items():
            project = Project.objects.filter(seed_key=key).first()
            if not project or project.cover_image or project.cover_image_alt:
                continue
            project.cover_image.name = self.stored_copy('covers', filename)
            project.cover_image_alt = alt
            project.save(update_fields=['cover_image', 'cover_image_alt', 'updated_at'])
            added += 1
        return added

    def seed_screenshots(self):
        added = 0
        for key, shots in seed_data.SCREENSHOTS.items():
            project = Project.objects.filter(seed_key=key).first()
            if not project or project.images.exists():
                continue
            for order, (filename, caption, alt) in enumerate(shots, start=1):
                ProjectImage.objects.create(
                    project=project, image=self.stored_copy('screenshots', filename),
                    caption=caption, alt_text=alt, order=order,
                )
                added += 1
        return added

    @staticmethod
    def stored_copy(folder, filename):
        """The media path of a seed image, copied into media storage the first time."""
        name = f'projects/{folder}/{filename}'
        if not default_storage.exists(name):  # reuse the file after a database reset
            with open(SEED_MEDIA_DIR / folder / filename, 'rb') as source:
                name = default_storage.save(name, File(source))
        return name

    def seed_profile_images(self):
        """Attach the headshot and banner to empty profile fields, once.

        The stored copy doubles as the "already given" marker: if Carlos later clears
        the image in the admin, the file is still in storage and it is not re-attached.
        """
        profile = Profile.load()
        added = []
        for field, filename in seed_data.PROFILE_IMAGES.items():
            name = f'profile/{filename}'
            if getattr(profile, field) or default_storage.exists(name):
                continue
            with open(SEED_MEDIA_DIR / 'profile' / filename, 'rb') as source:
                getattr(profile, field).name = default_storage.save(name, File(source))
            added.append(field)
        if added:
            profile.save(update_fields=added + ['updated_at'])
        return len(added)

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
