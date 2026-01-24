from django.test import TestCase
from django.urls import reverse
from .models import Program

class ProgramTests(TestCase):
    def setUp(self):
        self.program = Program.objects.create(
            title='Test Program',
            description='Test description',
            slug='test-program',
            is_active=True
        )

    def test_program_list_view(self):
        response = self.client.get(reverse('programs:list'))
        self.assertEqual(response.status_code, 200)

    def test_program_detail_view(self):
        response = self.client.get(reverse('programs:detail', args=[self.program.slug]))
        self.assertEqual(response.status_code, 200)
