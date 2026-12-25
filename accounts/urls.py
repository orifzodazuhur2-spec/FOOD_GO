from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('verify_code/<int:pk>/', views.verify_code, name='verify_code'),
    path('resend_code/<int:pk>/', views.resend_code, name='resend_code'),
    
]