from django.contrib import admin
from .models import Restaurant, Dish, Review


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'cuisine', 'city', 'is_open']
    list_filter = ['cuisine', 'city', 'is_open']
    search_fields = ['name']


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ['name', 'restaurant', 'price', 'is_available']
    list_filter = ['restaurant', 'is_available']
    search_fields = ['name']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['restaurant', 'author', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['text']