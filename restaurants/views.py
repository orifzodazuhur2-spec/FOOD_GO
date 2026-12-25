from django.shortcuts import render
from django.db.models import Avg, Sum
from .models import Restaurant, Dish

def home(request):
    new_restaurants = Restaurant.objects.filter(is_open=True).order_by('-created_at')[:6]

    best_restaurants = Restaurant.objects.annotate(avg_rating=Avg('reviews__rating')).filter(
        avg_rating__isnull=False).order_by('-avg_rating')[:4]

    popular_dishes = Dish.objects.annotate(sold=Sum('order_items__quantity')).order_by('-sold')[:8]

    return render(request, 'restaurants/home.html', {'new_restaurants': new_restaurants,
        'best_restaurants': best_restaurants,
        'popular_dishes': popular_dishes,
    })

