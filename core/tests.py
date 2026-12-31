from django.test import TestCase
from django.urls import reverse
from .models import BlogPost, Program, Project, VideoGallery


class CoreTests(TestCase):
    def test_public_pages_render(self):
        for name in ['home', 'about', 'our_work', 'projects', 'media', 'get_involved', 'blog', 'contact']:
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 200)

    def test_duplicate_titles_generate_unique_slugs(self):
        p1 = Project.objects.create(title='Clean Water', category='environment', description='Desc 1')
        p2 = Project.objects.create(title='Clean Water', category='environment', description='Desc 2')
        self.assertNotEqual(p1.slug, p2.slug)
        self.assertEqual(p2.slug, 'clean-water-1')

        b1 = BlogPost.objects.create(title='Field Update', content='Body 1', is_published=True)
        b2 = BlogPost.objects.create(title='Field Update', content='Body 2', is_published=True)
        self.assertNotEqual(b1.slug, b2.slug)
        self.assertEqual(b2.slug, 'field-update-1')

    def test_video_embed_url_conversion(self):
        v1 = VideoGallery(title='Watch', video_url='https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=5s')
        v2 = VideoGallery(title='Short', video_url='https://youtu.be/dQw4w9WgXcQ?si=abc')
        self.assertEqual(v1.embed_url(), 'https://www.youtube.com/embed/dQw4w9WgXcQ')
        self.assertEqual(v2.embed_url(), 'https://www.youtube.com/embed/dQw4w9WgXcQ')

    def test_drf_api_serializes_objectid_primary_keys(self):
        program = Program.objects.create(title='API Program', category='education', description='Details')
        resp = self.client.get('/api/programs/')
        self.assertEqual(resp.status_code, 200)
        payload = resp.json()
        self.assertEqual(len(payload), 1)
        self.assertEqual(payload[0]['id'], str(program.pk))

        contact_resp = self.client.post(
            '/api/contacts/',
            {'name': 'Tester', 'email': 'tester@example.com', 'subject': 'Hi', 'message': 'Hello'},
        )
        self.assertEqual(contact_resp.status_code, 201)

