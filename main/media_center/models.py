from django.db import models

class MediaItem(models.Model):
    MEDIA_TYPES = (
        ('news', 'News Article'),
        ('press_release', 'Press Release'),
        ('story', 'Success Story'),
        ('report', 'Report'),
        ('video', 'Video'),
        ('podcast', 'Podcast'),
        ('photo', 'Photo'),
    )
    
    title = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    media_type = models.CharField(max_length=20, choices=MEDIA_TYPES)
    summary = models.TextField(blank=True, help_text="Brief summary for listings")
    content = models.TextField()
    
    featured_image = models.ImageField(upload_to='media/', null=True, blank=True)
    video_url = models.URLField(blank=True, help_text="YouTube or Vimeo URL")
    audio_file = models.FileField(upload_to='media/audio/', null=True, blank=True)
    document_file = models.FileField(upload_to='media/documents/', null=True, blank=True)
    
    author = models.CharField(max_length=200, blank=True)
    source = models.CharField(max_length=200, blank=True)
    external_url = models.URLField(blank=True, help_text="Link to original article")
    
    published_date = models.DateTimeField()
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    
    views_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-published_date']
        verbose_name = 'Media Item'
        verbose_name_plural = 'Media Items'

class MediaGallery(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    slug = models.SlugField(unique=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title

class MediaGalleryImage(models.Model):
    gallery = models.ForeignKey(MediaGallery, on_delete=models.CASCADE, related_name='images')
    title = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to='media/gallery/')
    caption = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.gallery.title} - {self.title or 'Image'}"
    
    class Meta:
        ordering = ['order', '-created_at']
