from django.db import models
from django.utils import timezone

class ContactForm(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Contact Form'
        verbose_name_plural = 'Contact Forms'
    
    def __str__(self):
        return f"{self.name} - {self.subject}"
