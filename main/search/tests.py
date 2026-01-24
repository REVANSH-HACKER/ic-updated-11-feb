from django.test import TestCase
from django.urls import reverse
from .models import Search

class SearchTests(TestCase):
    def setUp(self):
        self.item = Search.objects.create(
            title='Test Search',
            description='Test description',
            slug='test-search',
            is_active=True
        )

    def test_search_list_view(self):
        response = self.client.get(reverse('search:list'))
        self.assertEqual(response.status_code, 200)

    def test_search_detail_view(self):
        response = self.client.get(reverse('search:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
