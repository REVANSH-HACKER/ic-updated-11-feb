from django.test import TestCase
from django.urls import reverse
from .models import Stories

class StoriesTests(TestCase):
    def setUp(self):
        self.item = Stories.objects.create(
            title='Test Stories',
            description='Test description',
            slug='test-stories',
            is_active=True
        )

    def test_stories_list_view(self):
        response = self.client.get(reverse('stories:list'))
        self.assertEqual(response.status_code, 200)

    def test_stories_detail_view(self):
        response = self.client.get(reverse('stories:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
