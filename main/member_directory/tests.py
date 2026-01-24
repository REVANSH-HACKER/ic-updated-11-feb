from django.test import TestCase
from django.urls import reverse
from .models import MemberDirectory

class MemberDirectoryTests(TestCase):
    def setUp(self):
        self.item = MemberDirectory.objects.create(
            title='Test Member Directory',
            description='Test description',
            slug='test-member_directory',
            is_active=True
        )

    def test_member_directory_list_view(self):
        response = self.client.get(reverse('member_directory:list'))
        self.assertEqual(response.status_code, 200)

    def test_member_directory_detail_view(self):
        response = self.client.get(reverse('member_directory:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
