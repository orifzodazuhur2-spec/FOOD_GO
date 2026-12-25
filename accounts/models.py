from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models import Sum

CITY_CHOICES = [
    ('dushanbe', 'Dushanbe'),
    ('khujand', 'Khujand'),
    ('bokhtar', 'Bokhtar'),
    ('kulob', 'Kulob'),
    ('vahdat', 'Vahdat'),
    ('other', 'other'),
]


class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=20, choices=CITY_CHOICES, blank=True)
    avatar = models.ImageField(upload_to='avatarr/', blank=True)
    bio = models.TextField(blank=True)

    def cart_count(self):
        result = self.cart_items.aggregate(total=Sum('quantity'))
        return result['total'] or 0

    def new_orders_count(self):
        from orders.models import Order

        return Order.objects.filter(
            restaurant__owner = self,
            status = 'new'
        ).count()

class EmailCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.code}'
    