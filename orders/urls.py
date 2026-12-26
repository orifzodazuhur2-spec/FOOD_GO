from django.urls import path
from . import views

urlpatterns = [
    path('cart-add/<int:pk>/', views.cart_add, name='cart-add'),
    path('cart/', views.cart, name='cart'),
]