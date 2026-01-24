from django.db import models

class Event(models.Model):
    EVENT_TYPES = (
        ('summit', 'Summit'),
        ('conference', 'Conference'),
        ('workshop', 'Workshop'),
        ('seminar', 'Seminar'),
        ('networking', 'Networking Event'),
        ('webinar', 'Webinar'),
    )
    
    STATUS_CHOICES = (
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    title = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    description = models.TextField()
    detailed_agenda = models.TextField(blank=True)
    
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    venue = models.CharField(max_length=300)
    address = models.TextField(blank=True)
    is_online = models.BooleanField(default=False)
    meeting_link = models.URLField(blank=True, help_text="For online events")
    
    featured_image = models.ImageField(upload_to='events/', null=True, blank=True)
    registration_required = models.BooleanField(default=False)
    registration_deadline = models.DateTimeField(null=True, blank=True)
    max_participants = models.IntegerField(null=True, blank=True)
    
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=30, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    is_featured = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-start_date']
        verbose_name = 'Event'
        verbose_name_plural = 'Events'

class EventRegistration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    organization = models.CharField(max_length=300, blank=True)
    position = models.CharField(max_length=200, blank=True)
    country = models.CharField(max_length=100, blank=True)
    dietary_requirements = models.CharField(max_length=500, blank=True)
    special_requirements = models.TextField(blank=True)
    
    registration_date = models.DateTimeField(auto_now_add=True)
    confirmed = models.BooleanField(default=False)
    attended = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.full_name} - {self.event.title}"
    
    class Meta:
        ordering = ['-registration_date']
        unique_together = ['event', 'email']

class EventGallery(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='gallery')
    title = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to='events/gallery/')
    caption = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.event.title} - {self.title or 'Image'}"
    
    class Meta:
        ordering = ['order', '-created_at']
