from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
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

    def test_all_six_course_projects_have_detail_pages(self):
        slugs = ['ai-chatbot', 'n8n-agent-workflow', 'langchain-agent', 'ai-studio-media',
                 'machine-learning', 'campus-skillswap']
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
        self.assertEqual(response.context['previous_project'].slug, 'n8n-agent-workflow')
        self.assertEqual(response.context['next_project'].slug, 'ai-studio-media')

    def test_home_shows_three_featured_projects(self):
        response = self.client.get(reverse('portfolio:home'))
        featured = [p.slug for p in response.context['featured_projects']]
        self.assertEqual(featured, ['ai-chatbot', 'n8n-agent-workflow', 'langchain-agent'])
        self.assertContains(response, 'View all projects')

    def test_projects_page_lists_course_projects_first_section(self):
        response = self.client.get(reverse('portfolio:project_list'))
        course = [p.slug for p in response.context['course_projects']]
        self.assertEqual(len(course), 8)  # the six required projects, then the ACE midterm and Learning Log
        self.assertEqual(course[-2:], ['ace-handy-man-services', 'learning-log'])
        self.assertContains(response, 'AI Course Projects')
        self.assertContains(response, 'Professional &amp; Independent Projects')

    def test_category_filter(self):
        response = self.client.get(reverse('portfolio:project_list'), {'category': 'automation'})
        self.assertEqual(
            [p.slug for p in response.context['course_projects']], ['n8n-agent-workflow', 'ace-handy-man-services'],
        )
        self.assertContains(response, 'filter-pill is-active')
        self.assertContains(response, 'AI &amp; Automation')

    def test_unknown_category_shows_everything(self):
        response = self.client.get(reverse('portfolio:project_list'), {'category': 'nonsense'})
        self.assertEqual(response.context['active_category'], '')
        self.assertEqual(len(response.context['course_projects']), 8)

    def test_draft_is_hidden_from_visitors(self):
        Project.objects.filter(slug='campus-skillswap').update(is_published=False)
        url = reverse('portfolio:project_detail', args=['campus-skillswap'])
        self.assertEqual(self.client.get(url).status_code, 404)
        listing = self.client.get(reverse('portfolio:project_list'))
        self.assertNotIn('campus-skillswap', [p.slug for p in listing.context['course_projects']])

    def test_draft_professional_projects_listed_for_staff_only(self):
        visitor_view = self.client.get(reverse('portfolio:project_list'))
        self.assertEqual([p.slug for p in visitor_view.context['other_projects']], ['gigo-sports'])
        self.client.force_login(self.staff)
        staff_view = self.client.get(reverse('portfolio:project_list'))
        self.assertEqual(len(staff_view.context['other_projects']), 4)
        self.assertContains(staff_view, 'badge-draft')

    def test_staff_can_preview_a_draft(self):
        Project.objects.filter(slug='campus-skillswap').update(is_published=False)
        self.client.force_login(self.staff)
        response = self.client.get(reverse('portfolio:project_detail', args=['campus-skillswap']))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Only you can see this note')
        self.assertContains(response, 'Edit in admin')

    def test_visitors_never_see_staff_tools(self):
        response = self.client.get(reverse('portfolio:project_detail', args=['ai-chatbot']))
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
        self.assertContains(response, '<title>Machine Learning · Carlos Alvarado</title>', html=False)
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
