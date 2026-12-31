from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountsTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            email='admin@example.com',
            full_name='Admin User',
            password='StrongPassword123!',
        )

    def test_register_requires_email_verification_and_shows_message_on_login(self):
        resp = self.client.post(
            reverse('register'),
            {
                'full_name': 'Jane Editor',
                'email': 'jane@example.com',
                'role': 'editor',
                'password': 'StrongPassword123!',
                'confirm_password': 'StrongPassword123!',
            },
        )
        self.assertRedirects(resp, reverse('verify_email_sent'))
        user = User.objects.get(email='jane@example.com')
        self.assertFalse(user.is_email_verified)
        self.assertTrue(user.is_active)
        self.assertEqual(len(mail.outbox), 1)

        login_resp = self.client.post(
            reverse('login'),
            {'username': 'jane@example.com', 'password': 'StrongPassword123!'},
            follow=True,
        )
        self.assertContains(login_resp, 'Please verify your email before logging in.')

    def test_admin_login_and_dashboard(self):
        resp = self.client.post(
            reverse('login'),
            {'username': 'admin@example.com', 'password': 'StrongPassword123!'},
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertRedirects(resp, reverse('dashboard'))

    def test_toggle_user_status_nonexistent_returns_404(self):
        self.client.force_login(self.admin)
        resp_missing = self.client.get(reverse('toggle_user_status', args=['000000000000000000000000']))
        self.assertEqual(resp_missing.status_code, 404)
        resp_invalid = self.client.get(reverse('toggle_user_status', args=['not-an-id']))
        self.assertEqual(resp_invalid.status_code, 404)
