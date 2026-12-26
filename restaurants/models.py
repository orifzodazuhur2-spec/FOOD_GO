from django.db import models
from django.conf import settings
from accounts.models import CITY_CHOICES

CITY_CHOICES = [
    ('dushanbe', 'Dushanbe'),
    ('khujand', 'Khujand'),
    ('bokhtar', 'Bokhtar'),
    ('kulob', 'Kulob'),
    ('vahdar', 'Vahdat'),
    ('other', 'other'),
]

CUISINE_CHOICES = [
    ('national', 'National'),
    ('fast_food', 'Fast food'),
    ('pizza', 'Pizza'),
    ('sushi', 'Sushi'),
    ('cafe', 'Cafe'),
    ('deserts', 'Deserts'),
]

class Restaurant(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name='restaurants')
    cuisine = models.CharField(max_length=20, choices=CUISINE_CHOICES)
    city = models.CharField(max_length=20, choices=CITY_CHOICES)
    addres = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)
    photo = models.ImageField(upload_to='restaurants/')
    delivery_price = models.PositiveIntegerField(default=0)
    min_order = models.PositiveIntegerField(default=0)
    is_open = models.BooleanField(default=True)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Dish(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='dishes')
    name = models.CharField(max_length=255)
    photo = models.ImageField(upload_to='dishes/', blank=True)
    description = models.TextField()
    price = models.PositiveIntegerField()
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Review(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='reviews')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(
        choices=[
            (1,'1'),
            (2,'2'),
            (3,'3'),
            (4,'4'),
            (5,'5'),
        ]
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.restaurant.name} - {self.rating}'