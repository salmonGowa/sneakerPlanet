from django.db import models
from django.contrib.auth.models import AbstractUser




class User(AbstractUser):
    email=models.EmailField(unique=True)
    username=models.CharField(max_length=100)
    bio=models.CharField(max_length=100)
    
    USERNAME_FIELD="email"
    REQUIRED_FIELDS=['username']
    
    def __str__(self):
        return self.username
    

class ContactUs(models.Model):
    full_name=models.CharField(max_length=60)
    email=models.CharField(max_length=100)
    subject=models.CharField(max_length=20)
    message=models.TextField(max_length=300)
    
    class Meta:
        verbose_name="Contacy Us"
        verbose_name_plural="Contact Us"
    
    
    def __str__(self):
        return self.full_name