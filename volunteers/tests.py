from django.test import TestCase
from django.urls import reverse
from .models import NewsletterSubscriber, Volunteer


class VolunteersTests(TestCase):
    def test_volunteer_signup_and_duplicate_email_error_rendered(self):
        payload = {
            'full_name': 'Sam Helper',
            'email': 'sam@example.com',
            'availability': 'weekends',
        }
        resp1 = self.client.post(reverse('volunteer'), payload)
        self.assertRedirects(resp1, reverse('get_involved'))
        self.assertEqual(Volunteer.objects.count(), 1)

        resp2 = self.client.post(reverse('volunteer'), payload)
        self.assertEqual(resp2.status_code, 200)
        self.assertContains(resp2, 'already exists')

    def test_newsletter_subscribe(self):
        resp = self.client.post(reverse('newsletter_subscribe'), {'email': 'reader@example.com'})
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(NewsletterSubscriber.objects.filter(email='reader@example.com').exists())
