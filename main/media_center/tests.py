from django.test import TestCase
from django.urls import reverse
from .models import MediaCenter

class MediaCenterTests(TestCase):
    def setUp(self):
        self.item = MediaCenter.objects.create(
            title='Test Media Center',
            description='Test description',
            slug='test-media_center',
            is_active=True
        )

    def test_media_center_list_view(self):
        response = self.client.get(reverse('media_center:list'))
        self.assertEqual(response.status_code, 200)

    def test_media_center_detail_view(self):
        response = self.client.get(reverse('media_center:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
