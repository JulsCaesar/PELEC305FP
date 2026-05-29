# reports/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.db.models import F

class Report(models.Model):
    STATUS_CHOICES = (
        ('submitted', 'Submitted'),
        ('reviewing', 'Reviewing'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    )
    
    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    )
    
    CATEGORY_CHOICES = (
        ('infrastructure', 'Infrastructure'),
        ('safety', 'Safety'),
        ('academic', 'Academic'),
        ('facilities', 'Facilities'),
        ('other', 'Other'),
    )
    
    # Core Information
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    location = models.CharField(max_length=200, blank=True)
    
    # Status & Priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='submitted')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='low')
    
    # Anonymity
    is_anonymous = models.BooleanField(default=False)
    submitter = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='submitted_reports'
    )
    
    # Metrics (cached for performance)
    upvote_count = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']  # Newest first by default
    
    def __str__(self):
        return f"Report #{self.id}: {self.title}"
    

    def save(self, *args, **kwargs):
        # 1. Auto-Priority Logic
        if not self.pk:  # Only runs on creation
            if self.category == 'safety' or self.upvote_count >= 50:
                self.priority = 'high'
        super().save(*args, **kwargs)

    # Add this method to the Report class
    def update_submitter_credibility(self, new_status):
        if not self.submitter or self.is_anonymous:
            return
        
        # Simple credibility algorithm
        if new_status == 'resolved':
            self.submitter.credibility_score = min(100.0, self.submitter.credibility_score + 5.0)
        elif new_status == 'dismissed':
            self.submitter.credibility_score = max(0.0, self.submitter.credibility_score - 10.0)
            
        self.submitter.save()
        # reports/models.py (continued)

class Vote(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        # CRITICAL: Prevents duplicate votes
        unique_together = ('report', 'user')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} upvoted Report #{self.report.id}"
    
    # reports/models.py (continued)

class Comment(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    is_system_notification = models.BooleanField(default=False)  # For automated updates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Comment on Report #{self.report.id} by {self.author.username}"
    
    