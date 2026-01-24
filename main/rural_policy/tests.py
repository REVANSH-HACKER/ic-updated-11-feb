from django.test import TestCase
from django.urls import reverse
from .models import RuralPolicy

class RuralPolicyTests(TestCase):
    def setUp(self):
        self.item = RuralPolicy.objects.create(
            title='Test Rural Policy',
            description='Test description',
            slug='test-rural_policy',
            is_active=True
        )

    def test_rural_policy_list_view(self):
        response = self.client.get(reverse('rural_policy:list'))
        self.assertEqual(response.status_code, 200)

    def test_rural_policy_detail_view(self):
        response = self.client.get(reverse('rural_policy:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
