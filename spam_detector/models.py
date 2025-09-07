from django.db import models
from django.utils import timezone

class EmailAnalysis(models.Model):
    SPAM_CHOICES = [
        ('spam', 'Spam'),
        ('ham', 'Ham (Not Spam)'),
    ]
    
    email_content = models.TextField()
    classification = models.CharField(max_length=10, choices=SPAM_CHOICES)
    confidence_score = models.FloatField()
    spam_indicators = models.JSONField(default=list)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Email Analysis'
        verbose_name_plural = 'Email Analyses'
    
    def __str__(self):
        return f"{self.classification.title()} - {self.confidence_score:.2f}% - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def is_spam(self):
        return self.classification == 'spam'
    
    @property
    def short_content(self):
        return self.email_content[:100] + '...' if len(self.email_content) > 100 else self.email_content

class SpamStatistics(models.Model):
    total_analyzed = models.IntegerField(default=0)
    spam_detected = models.IntegerField(default=0)
    ham_detected = models.IntegerField(default=0)
    accuracy_score = models.FloatField(default=0.0)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Spam Statistics'
        verbose_name_plural = 'Spam Statistics'
    
    def __str__(self):
        return f"Stats - Total: {self.total_analyzed}, Spam: {self.spam_detected}"
    
    @property
    def spam_rate(self):
        if self.total_analyzed == 0:
            return 0
        return (self.spam_detected / self.total_analyzed) * 100
