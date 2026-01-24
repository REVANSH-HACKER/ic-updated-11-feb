from django.test import TestCase
from django.urls import reverse
from .models import Education

class EducationTests(TestCase):
    def setUp(self):
        self.item = Education.objects.create(
            title='Test Education',
            description='Test description',
            slug='test-education',
            is_active=True
        )

    def test_education_list_view(self):
        response = self.client.get(reverse('education:list'))
        self.assertEqual(response.status_code, 200)

    def test_education_detail_view(self):
        response = self.client.get(reverse('education:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
