from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from portfolio.models import ContactMessage, Profile

VALID = {
    'name': 'Jane Recruiter',
    'email': 'jane@example.com',
    'subject': 'Internship opportunity',
    'message': 'Hello Carlos, I would like to talk about a role.',
    'website': '',
}


class ContactFormTests(TestCase):
    def setUp(self):
        cache.clear()  # the rate limit lives in the cache

    def post(self, **changes):
        return self.client.post(reverse('portfolio:contact'), {**VALID, **changes}, follow=True)

    def test_page_has_csrf_protected_form(self):
        response = self.client.get(reverse('portfolio:contact'))
        self.assertContains(response, 'csrfmiddlewaretoken')
        for field in ('name', 'email', 'subject', 'message'):
            self.assertContains(response, f'name="{field}"')

    def test_valid_message_is_saved_and_confirmed(self):
        response = self.post()
        self.assertRedirects(response, reverse('portfolio:contact'))
        self.assertContains(response, 'your message was received')
        message = ContactMessage.objects.get()
        self.assertEqual(message.email, 'jane@example.com')
        self.assertFalse(message.is_read)

    def test_invalid_input_shows_errors_and_saves_nothing(self):
        response = self.post(email='not-an-email', message='short')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_honeypot_submission_is_discarded(self):
        response = self.post(website='http://spam.example')
        self.assertContains(response, 'your message was received')  # bots learn nothing
        self.assertEqual(ContactMessage.objects.count(), 0)

    @override_settings(CONTACT_RATE_LIMIT=2)
    def test_rate_limit_per_visitor(self):
        self.post()
        self.post()
        response = self.post()
        self.assertContains(response, 'Too many messages')
        self.assertEqual(ContactMessage.objects.count(), 2)

    def test_no_email_sent_when_no_recipient_configured(self):
        self.post()
        self.assertEqual(len(mail.outbox), 0)

    def test_owner_notified_when_email_set(self):
        profile = Profile.load()
        profile.email = 'owner@example.com'
        profile.save()
        self.post()
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['owner@example.com'])
        self.assertEqual(mail.outbox[0].reply_to, ['jane@example.com'])
        self.assertIn('Internship opportunity', mail.outbox[0].subject)
