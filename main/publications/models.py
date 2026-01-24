from django.db import models

class Publication(models.Model):
    PUBLICATION_TYPES = (
        ('report', 'Research Report'),
        ('whitepaper', 'White Paper'),
        ('policy', 'Policy Document'),
        ('guideline', 'Guidelines'),
        ('manual', 'Manual'),
        ('brochure', 'Brochure'),
        ('newsletter', 'Newsletter Issue'),
    )
    
    title = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    publication_type = models.CharField(max_length=20, choices=PUBLICATION_TYPES)
    description = models.TextField()
    abstract = models.TextField(blank=True)
    
    author = models.CharField(max_length=200, blank=True)
    co_authors = models.TextField(blank=True, help_text="Comma-separated list of co-authors")
    
    cover_image = models.ImageField(upload_to='publications/covers/', null=True, blank=True)
    file = models.FileField(upload_to='publications/files/')
    file_size = models.CharField(max_length=50, blank=True, help_text="e.g., '2.5 MB'")
    page_count = models.IntegerField(null=True, blank=True)
    
    isbn = models.CharField(max_length=20, blank=True)
    doi = models.CharField(max_length=100, blank=True, help_text="Digital Object Identifier")
    
    published_date = models.DateField()
    version = models.CharField(max_length=20, default="1.0")
    
    is_featured = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)
    download_count = models.IntegerField(default=0)
    
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-published_date']
        verbose_name = 'Publication'
        verbose_name_plural = 'Publications'

class PublicationCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    slug = models.SlugField(unique=True)
    
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = 'Categories'
