from django.urls import path
from . import views

app_name = 'spam_detector'

urlpatterns = [
    path('', views.home, name='home'),

    path('api/analyze/', views.api_analyze_email, name='api_analyze_email'),
    path('api/stats/', views.api_get_stats, name='api_get_stats'),
    
    # path('analyze/', views.analyze_email, name='analyze_email'),
    # path('api/analyze/', views.api_analyze_email, name='api_analyze_email'),
    # path('api/stats/', views.api_get_stats, name='api_get_stats'),
    # path('dashboard/', views.dashboard, name='dashboard'),
    # path('recent-analysis/', views.recent_analysis, name='recent_analysis'),
]

