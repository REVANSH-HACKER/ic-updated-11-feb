from django.test import TestCase
from django.urls import reverse
from .models import Publications

class PublicationsTests(TestCase):
    def setUp(self):
        self.item = Publications.objects.create(
            title='Test Publications',
            description='Test description',
            slug='test-publications',
            is_active=True
        )

    def test_publications_list_view(self):
        response = self.client.get(reverse('publications:list'))
        self.assertEqual(response.status_code, 200)

    def test_publications_detail_view(self):
        response = self.client.get(reverse('publications:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
