import json
from django.test import TestCase
from django.urls import reverse
from core.models import Project
from .models import Donation


class DonationsTests(TestCase):
    def test_donate_preselects_project_and_completes_without_razorpay(self):
        project = Project.objects.create(title='School Kit', category='education', description='Books')
        get_resp = self.client.get(f"{reverse('donate')}?project={project.pk}")
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(get_resp.context['form'].initial.get('project'), project.pk)

        post_resp = self.client.post(
            reverse('donate'),
            {
                'donor_name': 'Alice Donor',
                'donor_email': 'alice@example.com',
                'amount': '1000',
                'payment_type': 'one_time',
                'project': project.pk,
            },
        )
        donation = Donation.objects.get(donor_email='alice@example.com')
        self.assertEqual(donation.status, 'completed')
        self.assertRedirects(post_resp, reverse('donation_success', args=[donation.pk]))

    def test_verify_payment_handles_invalid_json_gracefully(self):
        resp = self.client.post(reverse('verify_payment'), data='not-json', content_type='application/json')
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(json.loads(resp.content)['status'], 'invalid')
