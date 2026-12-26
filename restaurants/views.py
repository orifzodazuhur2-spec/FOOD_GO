from django.shortcuts import render,redirect,get_object_or_404
from django.db.models import Avg, Sum, Count
from .models import Restaurant, Dish, CUISINE_CHOICES, CITY_CHOICES

def home(request):
    new_restaurants = Restaurant.objects.filter(is_open=True).order_by('-created_at')[:6]

    best_restaurants = Restaurant.objects.annotate(avg_rating=Avg('reviews__rating')).filter(
        avg_rating__isnull=False).order_by('-avg_rating')[:4]

    popular_dishes = Dish.objects.annotate(sold=Sum('order_items__quantity')).order_by('-sold')[:8]

    return render(request, 'restaurants/home.html', {'new_restaurants': new_restaurants,
        'best_restaurants': best_restaurants,
        'popular_dishes': popular_dishes,
    })

def restaurant_list(request):
    restaurants = Restaurant.objects.select_related('owner').annotate(
        avg_rating=Avg('reviews__rating')
    )

    q = request.GET.get('q', '')
    dish = request.GET.get('dish', '')
    cuisine = request.GET.get('cuisine', '')
    city = request.GET.get('city', '')

    if q:
        restaurants = restaurants.filter(name__icontains=q)

    if dish: 
        restaurants = restaurants.filter(
            dishes__name__icontains=dish
        ).distinct()

    if cuisine:
        restaurants = restaurants.filter(cuisine=cuisine)

    if city:
        restaurants = restaurants.filter(city=city)

    if request.GET.get('free_delivery'):
        restaurants = restaurants.filter(delivery_price=0)

    if request.GET.get('open_now'):
        restaurants = restaurants.filter(is_open=True)

    sort = request.GET.get('sort', 'newest')

    if sort == 'rating':
        restaurants = restaurants.order_by('-avg_rating')
    elif sort == 'cheapest':
        restaurants = restaurants.order_by('delivery_price')
    elif sort == 'views':
        restaurants = restaurants.order_by('-views')
    else:
        restaurants = restaurants.order_by('-created_at')

    found_count = restaurants.count()

    stats = restaurants.aggregate(
        avg_delivery=Avg('delivery_price'),
        avg_min_order=Avg('min_order'),
    )

    return render(request, 'restaurants/restaurant_list.html', {'restaurants': restaurants,
        'found_count': found_count,
        'stats': stats,'q': q,'dish': dish,'cuisine': cuisine,'city': city,'sort': sort,
        'free_delivery': request.GET.get('free_delivery', ''),
        'open_now': request.GET.get('open_now', ''),
        'cuisine_choices': CUISINE_CHOICES,
        'city_choices': CITY_CHOICES,})

def restaurant_detail(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)

    restaurant.views += 1
    restaurant.save(update_fields=['views'])

    dishes = restaurant.dishes.all()

    reviews = restaurant.reviews.select_related(
        'author'
    ).order_by('-created_at')

    rating = restaurant.reviews.aggregate(
        avg_rating=Avg('rating'),
        reviews_count=Count('id'),
    )

    return render(request, 'restaurants/restaurant_detail.html', {
        'restaurant': restaurant,
        'dishes': dishes,
        'reviews': reviews,
        'rating': rating,
    })