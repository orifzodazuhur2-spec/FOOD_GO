from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('restaurants/', views.restaurant_list, name='restaurant-list'),
    path('cuisines/', views.cuisine_list, name='cuisines'),
    path('restaurant/<int:pk>/', views.restaurant_detail, name='restaurant-detail'),
    path('review-create/<int:pk>/', views.review_create, name='review-create'),
    path('review-delete/<int:pk>/', views.review_delete, name='review-delete'),
    path('stats/', views.statistics, name='statistics'),
]