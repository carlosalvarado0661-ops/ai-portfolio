from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from portfolio.models import Experience, Profile, Project, Skill


def seed():
    call_command('seed_portfolio', stdout=StringIO())


class SeedCommandTests(TestCase):
    def test_creates_the_six_required_course_projects(self):
        seed()
        course = Project.objects.filter(project_type=Project.ProjectType.COURSE, is_published=True)
        required = ['ai-chatbot', 'n8n-agent-workflow', 'langchain-agent', 'ai-studio-media',
                    'machine-learning', 'campus-skillswap']
        self.assertEqual(list(course.values_list('slug', flat=True)), required + ['ace-handy-man-services'])
        self.assertEqual(Project.objects.filter(is_featured=True).count(), 3)
        self.assertTrue(all(p.needs_review for p in course))

    def test_running_twice_changes_nothing(self):
        seed()
        counts = (Project.objects.count(), Skill.objects.count(), Experience.objects.count())
        seed()
        self.assertEqual((Project.objects.count(), Skill.objects.count(), Experience.objects.count()), counts)

    def test_never_overwrites_edits_even_after_renaming(self):
        seed()
        project = Project.objects.get(slug='ai-chatbot')
        project.title = 'Customer Support Chatbot'
        project.slug = 'customer-support-chatbot'
        project.business_problem = 'My real text.'
        project.save()
        profile = Profile.load()
        profile.short_bio = 'My real bio.'
        profile.github_url = ''
        profile.save()

        seed()

        course = Project.objects.filter(project_type=Project.ProjectType.COURSE)
        self.assertEqual(course.count(), 7)  # no duplicate for the renamed slug
        project.refresh_from_db()
        self.assertEqual(project.business_problem, 'My real text.')
        profile = Profile.load()
        self.assertEqual(profile.short_bio, 'My real bio.')
        self.assertEqual(profile.github_url, '')  # cleared on purpose, not refilled

    def test_other_projects_start_as_unpublished_drafts(self):
        seed()
        drafts = Project.objects.exclude(project_type=Project.ProjectType.COURSE)
        self.assertEqual(
            sorted(drafts.values_list('slug', flat=True)),
            ['ai-meeting-intelligence', 'gigo-sports', 'library-management-system', 'rfid-attendance-system'],
        )
        self.assertFalse(drafts.filter(is_published=True).exists())

    def test_deleted_suggested_skill_is_not_recreated(self):
        seed()
        Skill.objects.filter(name='R').delete()
        seed()
        self.assertFalse(Skill.objects.filter(name='R').exists())

    def test_only_confirmed_experience_is_published(self):
        seed()
        self.assertEqual(
            list(Experience.objects.published().values_list('organization', flat=True)),
            ['Baylor University'],
        )
        self.assertEqual(Experience.objects.filter(is_published=False).count(), 3)


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.admin = get_user_model().objects.create_superuser('admin', 'admin@example.com', 'pw-12345')

    def setUp(self):
        self.client.force_login(self.admin)

    def test_admin_pages_load(self):
        project = Project.objects.get(slug='langchain-agent')
        urls = [
            reverse('admin:index'),
            reverse('admin:portfolio_project_changelist'),
            reverse('admin:portfolio_project_change', args=[project.pk]),
            reverse('admin:portfolio_profile_change', args=[1]),
            reverse('admin:portfolio_skillcategory_changelist'),
            reverse('admin:portfolio_skill_changelist'),
            reverse('admin:portfolio_experience_changelist'),
            reverse('admin:portfolio_contactmessage_changelist'),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_profile_cannot_be_added_twice_or_deleted(self):
        self.assertEqual(self.client.get(reverse('admin:portfolio_profile_add')).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:portfolio_profile_delete', args=[1])).status_code, 403)

    def test_unpublish_action(self):
        ids = list(Project.objects.values_list('pk', flat=True)[:2])
        self.client.post(reverse('admin:portfolio_project_changelist'), {
            'action': 'unpublish', '_selected_action': ids,
        })
        self.assertEqual(Project.objects.filter(pk__in=ids, is_published=False).count(), 2)
