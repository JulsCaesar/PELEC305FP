# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('staff', 'Staff'),
        ('admin', 'Admin'),
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    credibility_score = models.FloatField(default=50.0)  # Starts at 50%, adjusts based on report quality
    phone_number = models.CharField(max_length=15, blank=True)
    
    # This is critical: Even if a report is "anonymous", 
    # we still need to know WHO submitted it (for credibility tracking)
    # The backend will hide this from admins when is_anonymous=True