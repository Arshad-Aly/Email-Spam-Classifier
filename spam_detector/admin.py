from django.contrib import admin
from .models import EmailAnalysis, SpamStatistics

@admin.register(EmailAnalysis)
class EmailAnalysisAdmin(admin.ModelAdmin):
    list_display = ['id', 'classification', 'confidence_score', 'short_content', 'created_at']
    list_filter = ['classification', 'created_at']
    search_fields = ['email_content']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    def short_content(self, obj):
        return obj.short_content
    short_content.short_description = 'Email Content Preview'

@admin.register(SpamStatistics)
class SpamStatisticsAdmin(admin.ModelAdmin):
    list_display = ['total_analyzed', 'spam_detected', 'ham_detected', 'spam_rate', 'accuracy_score', 'last_updated']
    readonly_fields = ['last_updated']
    
    def spam_rate(self, obj):
        return f"{obj.spam_rate:.1f}%"
    spam_rate.short_description = 'Spam Rate'