from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('restaurants/', views.restaurant_list, name='restaurant-list'),
    path('restaurant/<int:pk>/', views.restaurant_detail, name='restaurant-detail'),
]