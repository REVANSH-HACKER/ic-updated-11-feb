from django.test import TestCase
from django.urls import reverse
from .models import GovernanceMember

class GovernanceTests(TestCase):
    def setUp(self):
        self.member = GovernanceMember.objects.create(
            name='Test Member',
            position='Test Position',
            bio='Test bio',
            slug='test-member',
            is_active=True
        )

    def test_governance_list_view(self):
        response = self.client.get(reverse('governance:list'))
        self.assertEqual(response.status_code, 200)

    def test_governance_detail_view(self):
        response = self.client.get(reverse('governance:detail', args=[self.member.slug]))
        self.assertEqual(response.status_code, 200)
