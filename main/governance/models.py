from django.db import models

class GovernanceMember(models.Model):
    POSITION_CHOICES = (
        ('chairman', 'Chairman'),
        ('vice_chairman', 'Vice Chairman'),
        ('director', 'Director'),
        ('board_member', 'Board Member'),
        ('advisor', 'Advisor'),
        ('executive', 'Executive'),
    )
    
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    position = models.CharField(max_length=50, choices=POSITION_CHOICES)
    title = models.CharField(max_length=300, blank=True, help_text="Additional title/designation")
    bio = models.TextField()
    education = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    achievements = models.TextField(blank=True)
    
    profile_image = models.ImageField(upload_to='governance/', null=True, blank=True)
    email = models.EmailField(blank=True)
    linkedin_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    
    order = models.IntegerField(default=0, help_text="Display order")
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.position}"

class GovernanceDocument(models.Model):
    DOCUMENT_TYPES = (
        ('policy', 'Policy Document'),
        ('report', 'Report'),
        ('charter', 'Charter'),
        ('guideline', 'Guideline'),
        ('minutes', 'Meeting Minutes'),
    )
    
    title = models.CharField(max_length=300)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='governance/documents/')
    version = models.CharField(max_length=50, default="1.0")
    
    published_date = models.DateField()
    is_public = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-published_date']
    
    def __str__(self):
        return self.title
