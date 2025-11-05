from django.db import models
from django.contrib.auth.models import User

class Message(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('important', 'Important'),
    )
    message = models.TextField(blank=True,null=True)
    subject = models.TextField(blank=True,null=True)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    is_snoozed = models.BooleanField(default=False)
    is_stared = models.BooleanField(default=False)
    is_draft = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    is_spam = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    is_read = models.BooleanField(default=False)
    time_field = models.TimeField(auto_now=True)  
    date_field = models.DateField(auto_now=True)  
    # Add other necessary fields like message content, subject, timestamp, etc.
