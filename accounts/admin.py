from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, EmailCode


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username','email','first_name','last_name','is_active','is_staff',]
    search_fields = ['username', 'email']


@admin.register(EmailCode)
class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'created_at']
    search_fields = ['user__username', 'code']