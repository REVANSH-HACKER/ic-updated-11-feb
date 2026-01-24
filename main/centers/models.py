from django.db import models

class Center(models.Model):
    COUNTRY_CHOICES = (
        ('germany', 'Germany'),
        ('russia', 'Russia'),
        ('singapore', 'Singapore'),
        ('uae', 'UAE'),
        ('usa', 'USA'),
    )
    
    name = models.CharField(max_length=200)
    country = models.CharField(max_length=50, choices=COUNTRY_CHOICES)
    city = models.CharField(max_length=100)
    address = models.TextField()
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    
    description = models.TextField()
    services_offered = models.TextField(blank=True)
    featured_image = models.ImageField(upload_to='centers/', null=True, blank=True)
    
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.country}"

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Center'
        verbose_name_plural = 'Centers'

class CenterStaff(models.Model):
    center = models.ForeignKey(Center, on_delete=models.CASCADE, related_name='staff')
    name = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to='centers/staff/', null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.center.name}"
    
    class Meta:
        ordering = ['order', 'name']
