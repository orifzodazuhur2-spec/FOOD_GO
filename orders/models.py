from django.db import models
from django.conf import settings
from restaurants.models import Dish
from restaurants.models import Restaurant


class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart_items')
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveSmallIntegerField(default=1)

    def total(self):
        return self.quantity * self.dish.price

    def __str__(self):
        return f'{self.user.username} - {self.dish.name}'


class Order(models.Model):

    STATUS_CHOICES = [
        ('new', 'Нав'),
        ('cooking', 'Дар ҳоли пухтан'),
        ('on_the_way', 'Дар роҳ'),
        ('delivered', 'Расонида шуд'),
        ('cancelled', 'Бекор карда шуд'),
    ]

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    restaurants = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name= 'orders')
    address = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)
    comment = models.TextField(blank=True)
    delivery_price = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Order #{self.id} - {self.customer.username}'

class OrderItem(models.Model):
    dish = models.ForeignKey(Dish,on_delete=models.SET_NULL,null=True,related_name='order_items')
    order = models.ForeignKey(Order,on_delete=models.CASCADE,related_name='items',null=True,blank=True)
    name = models.CharField(max_length=255)
    price = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField()

    def total(self):
        return self.price * self.quantity


    def __str__(self):
        return f'{self.name} - {self.quantity}'
    