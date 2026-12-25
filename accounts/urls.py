from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('verify-code/<int:pk>/', views.verify_code, name='verify-code'),
    path('resend-code/<int:pk>/', views.resend_code, name='resend-code'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('password-reset-confirm/<int:pk>/',views.password_reset_confirm,name='password-reset-confirm'),
    path('password-reset/', views.password_reset, name='password-reset'),
    path('profile/', views.profile, name='profile'),
    path('profile-edit/', views.profile_edit, name='profile-edit'),
]