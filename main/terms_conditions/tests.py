from django.test import TestCase
from django.urls import reverse
from .models import TermsConditions

class TermsConditionsTests(TestCase):
    def setUp(self):
        self.item = TermsConditions.objects.create(
            title='Test Terms Conditions',
            description='Test description',
            slug='test-terms_conditions',
            is_active=True
        )

    def test_terms_conditions_list_view(self):
        response = self.client.get(reverse('terms_conditions:list'))
        self.assertEqual(response.status_code, 200)

    def test_terms_conditions_detail_view(self):
        response = self.client.get(reverse('terms_conditions:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
