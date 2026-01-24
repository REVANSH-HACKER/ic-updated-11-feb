from django.test import TestCase
from django.urls import reverse
from .models import Api

class ApiTests(TestCase):
    def setUp(self):
        self.item = Api.objects.create(
            title='Test Api',
            description='Test description',
            slug='test-api',
            is_active=True
        )

    def test_api_list_view(self):
        response = self.client.get(reverse('api:list'))
        self.assertEqual(response.status_code, 200)

    def test_api_detail_view(self):
        response = self.client.get(reverse('api:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
