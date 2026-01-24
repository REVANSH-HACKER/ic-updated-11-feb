from django.db import models
from Users.models import USER
from core.validators import image_validators, logo_validators

class Platform(models.Model):
    PLATFORM_TYPES = (
        ('brand_india', 'Brand India'),
        ('exim', 'EXIM Initiative'),
        ('healthcare', 'Healthcare'),
        ('innovation', 'Innovation'),
        ('investments', 'Investments'),
        ('sustainability', 'Sustainability'),
        ('technology', 'Technology'),
        ('investor_hub', 'India Investor Hub'),
        ('health_dialogue', 'India Health Dialogue'),
        ('rural_forum', 'Rural Economic Forum'),
    )
    
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    platform_type = models.CharField(max_length=50, choices=PLATFORM_TYPES)
    description = models.TextField()
    detailed_content = models.TextField(blank=True)
    featured_image = models.ImageField(
        upload_to='platforms/',
        null=True,
        blank=True,
        validators=image_validators,
        help_text='Upload JPG, PNG or WebP image (max 5MB)'
    )
    logo = models.ImageField(
        upload_to='platforms/logos/',
        null=True,
        blank=True,
        validators=logo_validators,
        help_text='Upload logo image (max 2MB)'
    )
    website_url = models.URLField(blank=True)
    contact_email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name

class PlatformFeature(models.Model):
    platform = models.ForeignKey(Platform, on_delete=models.CASCADE, related_name='features')
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=100, blank=True, help_text="CSS class for icon")
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.platform.name} - {self.title}"

class REFSummit(models.Model):
    title = models.CharField(max_length=200)
    year = models.IntegerField()
    date_from = models.DateField()
    date_to = models.DateField()
    venue = models.CharField(max_length=300)
    description = models.TextField()
    agenda = models.TextField(blank=True)
    registration_open = models.BooleanField(default=True)
    registration_deadline = models.DateField(null=True, blank=True)
    featured_image = models.ImageField(
        upload_to='ref_summit/',
        null=True,
        blank=True,
        validators=image_validators,
        help_text='Upload JPG, PNG or WebP image (max 5MB)'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"REF {self.year} Summit"

class REFRegistration(models.Model):
    PAYMENT_MODE_CHOICES = (
        ('bank_transfer', 'Bank Transfer'),
        ('credit_card', 'Credit Card'),
        ('paypal', 'PayPal'),
        ('wire_transfer', 'Wire Transfer'),
        ('cash', 'Cash'),
        ('other', 'Other'),
    )
    
    summit = models.ForeignKey(REFSummit, on_delete=models.CASCADE, related_name='registrations')
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    organization = models.CharField(max_length=300)
    position = models.CharField(max_length=200)
    country = models.CharField(max_length=100)
    area_of_interest = models.TextField()
    dietary_requirements = models.CharField(max_length=500, blank=True)
    accommodation_needed = models.BooleanField(default=False)
    
    payment_mode = models.CharField(max_length=50, choices=PAYMENT_MODE_CHOICES, default='bank_transfer')
    payment_done = models.CharField(max_length=200, default='No payment logic yet implemented', help_text='Payment status')
    payment_notes = models.TextField(blank=True, help_text='Additional payment information')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.full_name} - {self.summit.title}"