import tempfile
from io import StringIO

from django.conf import settings

from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from portfolio import seed_data
from portfolio.models import Experience, Profile, Project, Skill, is_placeholder


def seed():
    call_command('seed_portfolio', stdout=StringIO())


class SeedCommandTests(TestCase):
    def test_creates_the_five_required_course_projects_in_the_instructors_order(self):
        seed()
        course = Project.objects.filter(project_type=Project.ProjectType.COURSE, is_published=True)
        required = ['ace-handy-man-services', 'langchain-agent', 'movie-trailer', 'machine-learning', 'gigo-sports']
        self.assertEqual(
            list(course.values_list('slug', flat=True)), required + ['n8n-agent-workflow', 'learning-log'],
        )
        self.assertEqual(
            list(Project.objects.filter(is_featured=True).values_list('slug', flat=True)),
            ['ace-handy-man-services', 'langchain-agent', 'gigo-sports'],
        )
        self.assertTrue(all(p.needs_review for p in course))
        # The chatbot is a site assistant, not a project; Campus SkillSwap is not on the list.
        self.assertFalse(Project.objects.filter(slug__in=['ai-chatbot', 'campus-skillswap']).exists())

    def test_running_twice_changes_nothing(self):
        seed()
        counts = (Project.objects.count(), Skill.objects.count(), Experience.objects.count())
        seed()
        self.assertEqual((Project.objects.count(), Skill.objects.count(), Experience.objects.count()), counts)

    def test_never_overwrites_edits_even_after_renaming(self):
        seed()
        project = Project.objects.get(slug='machine-learning')
        project.title = 'Digit Recognition'
        project.slug = 'digit-recognition'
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

    def test_professional_projects_start_as_unpublished_drafts(self):
        seed()
        drafts = Project.objects.filter(project_type=Project.ProjectType.PROFESSIONAL)
        self.assertEqual(
            sorted(drafts.values_list('slug', flat=True)),
            ['ai-meeting-intelligence', 'library-management-system', 'rfid-attendance-system'],
        )
        self.assertFalse(drafts.filter(is_published=True).exists())

    def test_gigo_sports_is_the_required_pickleball_project(self):
        seed()
        gigo = Project.objects.get(slug='gigo-sports')
        self.assertEqual(gigo.project_type, Project.ProjectType.COURSE)
        self.assertTrue(gigo.is_published)
        self.assertEqual(gigo.demo_url, 'https://gigo-sports.onrender.com/')
        self.assertIn('Django', gigo.skills.values_list('name', flat=True))

    def test_learning_log_is_a_published_course_project_with_its_live_site(self):
        seed()
        project = Project.objects.get(slug='learning-log')
        self.assertTrue(project.is_published)
        self.assertEqual(project.demo_url, 'https://learning-log-6lwh.onrender.com/')
        self.assertEqual(project.github_url, '')  # its repository is private

    def test_old_gigo_draft_text_is_upgraded_but_edits_are_kept(self):
        # A database seeded before GIGO Sports was filled in still holds the old seed text.
        seed()
        old = seed_data.PREVIOUS_SEED_VALUES['gigo-sports']
        Project.objects.filter(slug='gigo-sports').update(is_published=False, **old)
        Project.objects.filter(slug='gigo-sports').update(business_value='My own words.')

        seed()

        gigo = Project.objects.get(slug='gigo-sports')
        self.assertIn('weekly league planner', gigo.summary)
        self.assertEqual(gigo.github_url, 'https://github.com/carlosalvarado0661-ops/gigo-sports')
        self.assertEqual(gigo.contribution, seed_data.GIGO_CONTRIBUTION)
        self.assertEqual(gigo.challenge, seed_data.GIGO_CHALLENGE)
        self.assertEqual(gigo.business_value, 'My own words.')
        self.assertFalse(gigo.is_published)  # publishing is never changed on an existing project

    def test_case_studies_have_no_placeholders_left(self):
        seed()
        for slug in ('ace-handy-man-services', 'gigo-sports', 'learning-log', 'langchain-agent',
                     'machine-learning', 'movie-trailer'):
            project = Project.objects.get(slug=slug)
            for field in ('business_problem', 'solution_overview', 'tools_used', 'key_features',
                          'contribution', 'challenge', 'lessons_learned', 'business_value'):
                with self.subTest(slug=slug, field=field):
                    self.assertTrue(getattr(project, field))
                    self.assertFalse(is_placeholder(getattr(project, field)))

    def test_live_site_screenshots_become_cover_images(self):
        seed()
        for slug in ('ace-handy-man-services', 'gigo-sports', 'learning-log', 'machine-learning'):
            project = Project.objects.get(slug=slug)
            with self.subTest(slug=slug):
                self.assertEqual(project.cover_image.name, f'projects/covers/{slug}.png')
                self.assertTrue(project.cover_image.storage.exists(project.cover_image.name))
                self.assertTrue(project.cover_image_alt)
                self.assertTrue(settings.MEDIA_ROOT.startswith(tempfile.gettempdir()))  # never the real media/

    @staticmethod
    def forget_stored_profile_images():
        # Tests share one temporary MEDIA_ROOT; start each of these from an empty disk.
        for filename in seed_data.PROFILE_IMAGES.values():
            default_storage.delete(f'profile/{filename}')

    def test_profile_gets_headshot_and_banner_once(self):
        self.forget_stored_profile_images()
        seed()
        profile = Profile.load()
        self.assertEqual(profile.headshot.name, 'profile/headshot.jpg')
        self.assertEqual(profile.cover_image.name, 'profile/cover-banner.jpg')
        self.assertTrue(default_storage.exists('profile/headshot.jpg'))
        Profile.objects.filter(pk=profile.pk).update(headshot='')  # cleared in the admin
        seed()
        self.assertFalse(Profile.load().headshot)

    def test_profile_images_never_replace_uploaded_ones(self):
        self.forget_stored_profile_images()
        Profile.load()
        Profile.objects.update(headshot='profile/my-own-photo.jpg')
        seed()
        profile = Profile.load()
        self.assertEqual(profile.headshot.name, 'profile/my-own-photo.jpg')
        self.assertEqual(profile.cover_image.name, 'profile/cover-banner.jpg')

    def test_ml_project_gets_its_scripts_charts_as_screenshots_once(self):
        seed()
        project = Project.objects.get(slug='machine-learning')
        names = [image.image.name for image in project.images.all()]
        self.assertEqual(names, ['projects/screenshots/machine-learning-digits.png',
                                 'projects/screenshots/machine-learning-confusion-matrix.png'])
        self.assertTrue(all(image.alt_text and image.caption for image in project.images.all()))
        project.images.last().delete()  # removed in the admin: not brought back
        seed()
        self.assertEqual(project.images.count(), 1)

    def test_movie_trailer_plays_its_youtube_video_with_its_own_images(self):
        seed()
        project = Project.objects.get(slug='movie-trailer')
        self.assertEqual(project.video_embed_url, 'https://www.youtube-nocookie.com/embed/-qLrx38rNhk?rel=0')
        self.assertEqual(project.cover_image.name, 'projects/covers/movie-trailer.jpg')
        self.assertEqual(
            [image.image.name.rsplit('/', 1)[1] for image in project.images.all()],
            ['movie-trailer-hero-poster.jpg', 'movie-trailer-world-poster.jpg', 'movie-trailer-mystery-poster.jpg'],
        )

    def test_langchain_page_describes_the_job_search_agent(self):
        seed()
        project = Project.objects.get(slug='langchain-agent')
        self.assertEqual(project.title, 'LangChain Job Search Agent')
        self.assertIn('Adzuna', project.solution_overview)
        self.assertEqual(project.github_url, 'https://github.com/carlosalvarado0661-ops/langchain-job-search')

    def test_an_older_seed_gets_the_langchain_github_link(self):
        seed()
        Project.objects.filter(slug='langchain-agent').update(github_url='')  # as seeded before the repo existed
        seed()
        self.assertEqual(
            Project.objects.get(slug='langchain-agent').github_url,
            'https://github.com/carlosalvarado0661-ops/langchain-job-search',
        )

    def test_a_cleared_cover_is_not_brought_back(self):
        seed()
        Project.objects.filter(slug='gigo-sports').update(cover_image='')  # cleared in the admin; alt text stays
        Project.objects.filter(slug='learning-log').update(cover_image='projects/covers/mine.png')
        seed()
        self.assertFalse(Project.objects.get(slug='gigo-sports').cover_image)
        self.assertEqual(Project.objects.get(slug='learning-log').cover_image.name, 'projects/covers/mine.png')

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
