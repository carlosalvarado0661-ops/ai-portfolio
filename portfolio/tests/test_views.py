from io import StringIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from portfolio.models import Experience, Profile, Project

SECTION_TITLES = [
    'Business Problem', 'Solution Overview', 'Tools Used', 'Key Features', 'My Role &amp; Contribution',
    'Biggest Challenge', 'What I Learned', 'Screenshots &amp; Visuals', 'Business Value', 'GitHub &amp; Demo',
]


class PortfolioPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_portfolio', stdout=StringIO())
        cls.staff = get_user_model().objects.create_user('owner', password='pw-12345', is_staff=True)

    def test_every_page_loads_for_visitors(self):
        names = ['home', 'about', 'project_list', 'skills', 'resume', 'contact']
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(f'portfolio:{name}')).status_code, 200)

    def test_all_five_required_projects_have_detail_pages(self):
        slugs = ['ace-handy-man-services', 'langchain-agent', 'movie-trailer', 'machine-learning', 'gigo-sports']
        for slug in slugs:
            with self.subTest(slug=slug):
                response = self.client.get(reverse('portfolio:project_detail', args=[slug]))
                self.assertEqual(response.status_code, 200)

    def test_detail_page_has_all_ten_case_study_sections(self):
        response = self.client.get(reverse('portfolio:project_detail', args=['langchain-agent']))
        for title in SECTION_TITLES:
            self.assertContains(response, title)
        self.assertContains(response, 'Home</a>')  # breadcrumb

    def test_previous_and_next_follow_display_order(self):
        response = self.client.get(reverse('portfolio:project_detail', args=['langchain-agent']))
        self.assertEqual(response.context['previous_project'].slug, 'ace-handy-man-services')
        self.assertEqual(response.context['next_project'].slug, 'movie-trailer')

    def test_home_shows_three_featured_projects(self):
        response = self.client.get(reverse('portfolio:home'))
        featured = [p.slug for p in response.context['featured_projects']]
        self.assertEqual(featured, ['ace-handy-man-services', 'langchain-agent', 'gigo-sports'])
        self.assertContains(response, 'View all projects')

    def test_projects_page_lists_course_projects_first_section(self):
        response = self.client.get(reverse('portfolio:project_list'))
        course = [p.slug for p in response.context['course_projects']]
        # The five required projects in the instructor's order, then the two extras
        self.assertEqual(course, ['ace-handy-man-services', 'langchain-agent', 'movie-trailer', 'machine-learning', 'gigo-sports'] + ['n8n-agent-workflow', 'learning-log'])
        self.assertContains(response, 'AI Course Projects')
        self.assertContains(response, 'Professional &amp; Independent Projects')

    def test_category_filter(self):
        response = self.client.get(reverse('portfolio:project_list'), {'category': 'automation'})
        self.assertEqual(
            [p.slug for p in response.context['course_projects']], ['ace-handy-man-services', 'n8n-agent-workflow'],
        )
        self.assertContains(response, 'filter-pill is-active')
        self.assertContains(response, 'AI &amp; Automation')

    def test_unknown_category_shows_everything(self):
        response = self.client.get(reverse('portfolio:project_list'), {'category': 'nonsense'})
        self.assertEqual(response.context['active_category'], '')
        self.assertEqual(len(response.context['course_projects']), 7)

    def test_draft_is_hidden_from_visitors(self):
        Project.objects.filter(slug='movie-trailer').update(is_published=False)
        url = reverse('portfolio:project_detail', args=['movie-trailer'])
        self.assertEqual(self.client.get(url).status_code, 404)
        listing = self.client.get(reverse('portfolio:project_list'))
        self.assertNotIn('movie-trailer', [p.slug for p in listing.context['course_projects']])

    def test_draft_professional_projects_listed_for_staff_only(self):
        visitor_view = self.client.get(reverse('portfolio:project_list'))
        self.assertEqual(visitor_view.context['other_projects'], [])
        self.assertContains(visitor_view, 'being prepared')
        self.client.force_login(self.staff)
        staff_view = self.client.get(reverse('portfolio:project_list'))
        self.assertEqual(len(staff_view.context['other_projects']), 3)
        self.assertContains(staff_view, 'badge-draft')

    def test_staff_can_preview_a_draft(self):
        Project.objects.filter(slug='movie-trailer').update(is_published=False)
        self.client.force_login(self.staff)
        response = self.client.get(reverse('portfolio:project_detail', args=['movie-trailer']))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Only you can see this note')
        self.assertContains(response, 'Edit in admin')

    def test_visitors_never_see_staff_tools(self):
        response = self.client.get(reverse('portfolio:project_detail', args=['machine-learning']))
        self.assertNotContains(response, 'Edit in admin')
        self.assertNotContains(response, 'Log out')

    def test_unknown_project_returns_styled_404(self):
        response = self.client.get('/projects/does-not-exist/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'Page not found.', status_code=404)

    def test_nav_marks_the_current_page(self):
        response = self.client.get(reverse('portfolio:skills'))
        self.assertContains(response, 'class="nav-link active" href="/skills/" aria-current="page"')

    def test_social_links_appear_only_when_set(self):
        response = self.client.get(reverse('portfolio:home'))
        self.assertNotContains(response, 'bi-linkedin')
        self.assertContains(response, 'https://github.com/carlosalvarado0661-ops')
        profile = Profile.load()
        profile.linkedin_url = 'https://www.linkedin.com/in/example'
        profile.save()
        self.assertContains(self.client.get(reverse('portfolio:home')), 'bi-linkedin')

    def test_draft_experience_is_not_shown(self):
        response = self.client.get(reverse('portfolio:about'))
        self.assertContains(response, 'Baylor University')
        self.assertNotContains(response, 'Kumho Tire Mexico')
        Experience.objects.filter(organization='Kumho Tire Mexico').update(is_published=True, title='Intern')
        self.assertContains(self.client.get(reverse('portfolio:about')), 'Kumho Tire Mexico')

    def test_resume_without_pdf_hides_download(self):
        response = self.client.get(reverse('portfolio:resume'))
        self.assertNotContains(response, 'Download résumé')
        self.assertNotContains(response, '<iframe')

    def test_seo_tags(self):
        response = self.client.get(reverse('portfolio:project_detail', args=['machine-learning']))
        self.assertContains(response, '<title>Machine Learning: Handwritten Digit Recognition · Carlos Alvarado</title>', html=False)
        self.assertContains(response, '<meta name="description"')
        self.assertContains(response, 'rel="canonical"')

    def test_sitemap_and_robots(self):
        sitemap = self.client.get('/sitemap.xml')
        self.assertContains(sitemap, '/projects/langchain-agent/')
        robots = self.client.get('/robots.txt')
        self.assertEqual(robots['Content-Type'], 'text/plain')
        self.assertContains(robots, 'Disallow: /admin/')


class AuthenticationTests(TestCase):
    def test_login_page_and_no_public_registration(self):
        self.assertEqual(self.client.get(reverse('accounts:login')).status_code, 200)
        self.assertEqual(self.client.get('/accounts/register/').status_code, 404)

    def test_staff_login_and_logout(self):
        get_user_model().objects.create_user('owner', password='pw-12345', is_staff=True)
        response = self.client.post(reverse('accounts:login'), {'username': 'owner', 'password': 'pw-12345'})
        self.assertRedirects(response, reverse('portfolio:home'))
        self.assertContains(self.client.get(reverse('portfolio:home')), 'Log out')
        self.client.post(reverse('accounts:logout'))
        self.assertNotContains(self.client.get(reverse('portfolio:home')), 'Log out')

    def test_admin_requires_login(self):
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 302)


class ProjectVideoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_portfolio', stdout=StringIO())

    def test_youtube_links_become_a_privacy_enhanced_player(self):
        project = Project.objects.get(slug='movie-trailer')
        for link in ('https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=5', 'https://youtu.be/dQw4w9WgXcQ',
                     'https://youtube.com/shorts/dQw4w9WgXcQ', 'https://m.youtube.com/watch?v=dQw4w9WgXcQ'):
            with self.subTest(link=link):
                project.video_url = link
                project.full_clean()
                self.assertEqual(project.video_embed_url, 'https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ?rel=0')

    def test_other_links_are_rejected(self):
        project = Project.objects.get(slug='movie-trailer')
        for link in ('https://vimeo.com/123', 'https://www.youtube.com/watch?v=short',
                     'https://evil.example/youtube.com/watch?v=dQw4w9WgXcQ'):
            with self.subTest(link=link):
                project.video_url = link
                with self.assertRaises(ValidationError):
                    project.full_clean()
                self.assertEqual(project.video_embed_url, '')

    def test_video_plays_on_the_project_page(self):
        Project.objects.filter(slug='movie-trailer').update(video_url='https://youtu.be/dQw4w9WgXcQ')
        response = self.client.get(reverse('portfolio:project_detail', args=['movie-trailer']))
        self.assertContains(response, 'src="https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ?rel=0"')
        self.assertContains(response, 'allowfullscreen')

    def test_no_player_without_a_video(self):
        Project.objects.filter(slug='movie-trailer').update(video_url='')
        response = self.client.get(reverse('portfolio:project_detail', args=['movie-trailer']))
        self.assertNotContains(response, 'youtube-nocookie.com')



class ChatbaseBubbleTests(TestCase):
    """The "Ask about Carlos" Chatbase bubble required by the assignment."""

    def test_every_public_page_loads_the_bubble(self):
        for name in ('portfolio:home', 'portfolio:about', 'portfolio:project_list', 'portfolio:contact'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, 'https://www.chatbase.co/embed.min.js')
                self.assertContains(response, 'script.id="Liqr5d_UM2wZArmCmNhzV"')

    @override_settings(CHATBASE_AGENT_ID='')
    def test_an_empty_agent_id_hides_the_bubble(self):
        self.assertNotContains(self.client.get(reverse('portfolio:home')), 'chatbase')

    @override_settings(CHATBASE_AGENT_ID='x";alert(1);"')
    def test_the_agent_id_cannot_break_out_of_the_script(self):
        response = self.client.get(reverse('portfolio:home'))
        self.assertNotContains(response, 'x";alert(1)')
