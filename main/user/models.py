from django.db import models
from django.contrib.auth.models import AbstractUser
from core.validators import profile_pic_validators

# Create your models here.

class USER(AbstractUser):

    profile_pic = models.ImageField(
        upload_to='profile/picture/',
        null=True,
        blank=True,
        validators=profile_pic_validators,
        help_text='Upload JPG, PNG or WebP image (max 3MB)'
    )
    mobile = models.CharField(max_length=20, db_index=True, null=True,blank=True)
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    country = models.CharField(max_length=100, blank=True)
    area_of_interest = models.CharField(max_length=1000, blank=True)
    organization = models.CharField(max_length=500, blank=True)
    position_in_org = models.CharField(max_length=500, blank=True)
    Address = models.TextField(blank=True)

    def __str__(self):
        return f"{self.username} {self.first_name} {self.email} {self.is_admin}"
    
    

   








