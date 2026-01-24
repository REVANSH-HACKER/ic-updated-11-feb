from django.test import TestCase
from django.urls import reverse
from .models import Centers

class CentersTests(TestCase):
    def setUp(self):
        self.item = Centers.objects.create(
            title='Test Centers',
            description='Test description',
            slug='test-centers',
            is_active=True
        )

    def test_centers_list_view(self):
        response = self.client.get(reverse('centers:list'))
        self.assertEqual(response.status_code, 200)

    def test_centers_detail_view(self):
        response = self.client.get(reverse('centers:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
