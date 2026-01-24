from django.test import TestCase
from django.urls import reverse
from .models import About

class AboutTests(TestCase):
    def setUp(self):
        self.item = About.objects.create(
            title='Test About',
            description='Test description',
            slug='test-about',
            is_active=True
        )

    def test_about_list_view(self):
        response = self.client.get(reverse('about:list'))
        self.assertEqual(response.status_code, 200)

    def test_about_detail_view(self):
        response = self.client.get(reverse('about:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
