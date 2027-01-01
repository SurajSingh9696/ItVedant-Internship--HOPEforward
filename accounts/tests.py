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

    def test_changing_role_syncs_admin_portal_access(self):
        user = User.objects.create_user(
            email='member@example.com',
            full_name='Regular Member',
            password='StrongPassword123!',
            role='viewer',
        )
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

        user.role = 'admin'
        user.save()
        user.refresh_from_db()
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

        self.client.force_login(user)
        self.assertEqual(self.client.get('/admin/').status_code, 200)

        user.role = 'viewer'
        user.save()
        user.refresh_from_db()
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_admin_sees_only_admin_navigation_not_normal_user_nav(self):
        self.client.force_login(self.admin)
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'HopeForward Admin')
        self.assertContains(resp, 'Manage Users')
        self.assertContains(resp, 'Admin Panel')
        self.assertNotContains(resp, 'Get Involved')
        self.assertNotContains(resp, 'Our Work')
        self.assertNotContains(resp, 'Newsletter')

        self.client.logout()
        normal_user = User.objects.create_user(
            email='viewer@example.com',
            full_name='Viewer User',
            password='StrongPassword123!',
            role='viewer',
        )
        self.client.force_login(normal_user)
        user_resp = self.client.get(reverse('home'))
        self.assertEqual(user_resp.status_code, 200)
        self.assertContains(user_resp, 'Get Involved')
        self.assertContains(user_resp, 'Donate')
        self.assertNotContains(user_resp, 'HopeForward Admin')
        self.assertNotContains(user_resp, 'Manage Users')
