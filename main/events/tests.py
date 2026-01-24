from django.test import TestCase
from django.urls import reverse
from .models import Events

class EventsTests(TestCase):
    def setUp(self):
        self.item = Events.objects.create(
            title='Test Events',
            description='Test description',
            slug='test-events',
            is_active=True
        )

    def test_events_list_view(self):
        response = self.client.get(reverse('events:list'))
        self.assertEqual(response.status_code, 200)

    def test_events_detail_view(self):
        response = self.client.get(reverse('events:detail', args=[self.item.slug]))
        self.assertEqual(response.status_code, 200)
