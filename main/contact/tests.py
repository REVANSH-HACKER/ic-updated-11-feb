from django.test import TestCase
from django.urls import reverse
from .models import Contact

class ContactTests(TestCase):
    def setUp(self):
        self.item = Contact.objects.create(
            title='Test Contact',
            description='Test description',
            slug='test-contact',
            is_active=True
        )

    def test_contact_list_view(self):
        response = self.client.get(reverse('contact:list'))
        self.assertEqual(response.status_code, 200)

    def test_contact_detail_view(self):
        response = self.client.get(reverse('contact:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
