from django.db import models
from django.urls import reverse
from django.utils.text import slugify

class Platform(models.Model):
    """Model for different platforms/initiatives"""

    PLATFORM_TYPES = [
        ('health', 'Health Initiative'),
        ('investment', 'Investment Hub'),
        ('rural', 'Rural Development'),
        ('education', 'Education Platform'),
        ('technology', 'Technology Platform'),
        ('sustainability', 'Sustainability Initiative'),
    ]

    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    platform_type = models.CharField(max_length=20, choices=PLATFORM_TYPES)
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    logo = models.ImageField(upload_to='platforms/logos/', blank=True, null=True)
    banner_image = models.ImageField(upload_to='platforms/banners/', blank=True, null=True)
    website_url = models.URLField(blank=True, null=True)
    contact_email = models.EmailField(blank=True, null=True)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)

    # Content
    mission = models.TextField(blank=True)
    vision = models.TextField(blank=True)
    objectives = models.TextField(blank=True)
    achievements = models.TextField(blank=True)

    # SEO
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    meta_keywords = models.CharField(max_length=200, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name = 'Platform'
        verbose_name_plural = 'Platforms'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('platforms:detail', kwargs={'slug': self.slug})

    @property
    def get_meta_title(self):
        return self.meta_title or f"{self.name} - India Chamber"

    @property
    def get_meta_description(self):
        return self.meta_description or self.short_description or self.description[:160]


class PlatformMember(models.Model):
    """Members/Leaders of platforms"""

    ROLES = [
        ('chairman', 'Chairman'),
        ('president', 'President'),
        ('vice_president', 'Vice President'),
        ('director', 'Director'),
        ('member', 'Member'),
        ('advisor', 'Advisor'),
        ('coordinator', 'Coordinator'),
    ]

    platform = models.ForeignKey(Platform, on_delete=models.CASCADE, related_name='members')
    name = models.CharField(max_length=200)
    role = models.CharField(max_length=20, choices=ROLES)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to='platforms/members/', blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']
        unique_together = ['platform', 'name']

    def __str__(self):
        return f"{self.name} - {self.platform.name}"


class PlatformDocument(models.Model):
    """Documents related to platforms"""

    DOCUMENT_TYPES = [
        ('policy', 'Policy Document'),
        ('report', 'Annual Report'),
        ('guideline', 'Guidelines'),
        ('brochure', 'Brochure'),
        ('presentation', 'Presentation'),
        ('other', 'Other'),
    ]

    platform = models.ForeignKey(Platform, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=200)
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to='platforms/documents/')
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=True)
    download_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.platform.name}"
