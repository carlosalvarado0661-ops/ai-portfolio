from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from portfolio.models import Profile, Project, is_placeholder, split_lines
from portfolio.validators import validate_file_size, validate_pdf_signature


def make_project(**fields):
    defaults = {
        'title': 'Demo', 'slug': 'demo', 'summary': 'One sentence.',
        'category': Project.Category.AI, 'is_published': True,
    }
    defaults.update(fields)
    return Project.objects.create(**defaults)


class ProjectModelTests(TestCase):
    def test_tag_list_splits_and_strips(self):
        project = make_project(tech_tags=' Python, LangChain ,, OpenAI ')
        self.assertEqual(project.tag_list(), ['Python', 'LangChain', 'OpenAI'])

    def test_tool_list_separates_tool_and_detail(self):
        project = make_project(tools_used='LangChain — agent framework\nPython\nDocker - containers')
        self.assertEqual(
            project.tool_list(),
            [('LangChain', 'agent framework'), ('Python', ''), ('Docker', 'containers')],
        )

    def test_tool_list_keeps_placeholder_lines_whole(self):
        project = make_project(tools_used='[Placeholder: list each tool]')
        self.assertEqual(project.tool_list(), [('[Placeholder: list each tool]', '')])

    def test_feature_list_ignores_blank_lines_and_bullets(self):
        project = make_project(key_features='- First\n\n• Second\n  Third  ')
        self.assertEqual(project.feature_list(), ['First', 'Second', 'Third'])

    def test_display_label_defaults_to_category(self):
        self.assertEqual(make_project().display_label, 'Artificial Intelligence')
        self.assertEqual(make_project(slug='b', eyebrow='Generative AI').display_label, 'Generative AI')

    def test_absolute_url_uses_slug(self):
        self.assertEqual(make_project().get_absolute_url(), '/projects/demo/')

    def test_visible_to_hides_drafts_from_visitors_only(self):
        make_project(slug='live')
        make_project(slug='draft', is_published=False)
        staff = get_user_model().objects.create_user('owner', password='x', is_staff=True)
        visitor = get_user_model().objects.create_user('visitor', password='x')
        self.assertEqual(list(Project.objects.visible_to(visitor).values_list('slug', flat=True)), ['live'])
        self.assertEqual(Project.objects.visible_to(staff).count(), 2)


class ProfileModelTests(TestCase):
    def test_load_returns_a_single_profile(self):
        first = Profile.load()
        second = Profile.load()
        self.assertEqual(first.pk, 1)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(Profile.objects.count(), 1)

    def test_save_always_uses_the_same_row(self):
        Profile(full_name='Someone Else').save()
        self.assertEqual(Profile.objects.count(), 1)
        self.assertEqual(Profile.load().full_name, 'Someone Else')

    def test_initials(self):
        self.assertEqual(Profile(full_name='Carlos Alvarado').initials, 'CA')


class HelperTests(TestCase):
    def test_split_lines(self):
        self.assertEqual(split_lines('a\n\n b \n'), ['a', 'b'])
        self.assertEqual(split_lines(''), [])

    def test_is_placeholder(self):
        self.assertTrue(is_placeholder('  [Placeholder: write me]'))
        self.assertFalse(is_placeholder('Real text'))


class ValidatorTests(TestCase):
    def test_pdf_signature_accepts_real_pdf(self):
        validate_pdf_signature(SimpleUploadedFile('cv.pdf', b'%PDF-1.7 content', content_type='application/pdf'))

    def test_pdf_signature_rejects_renamed_file(self):
        fake = SimpleUploadedFile('cv.pdf', b'<html>not a pdf</html>', content_type='application/pdf')
        with self.assertRaises(ValidationError):
            validate_pdf_signature(fake)

    def test_file_size_limit(self):
        big = SimpleUploadedFile('big.png', b'0' * (5 * 1024 * 1024 + 1), content_type='image/png')
        with self.assertRaises(ValidationError):
            validate_file_size(big)
