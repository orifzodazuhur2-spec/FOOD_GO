from django.shortcuts import render,redirect,get_object_or_404
from django.db.models import Avg, Sum, Count, Q
from .models import Restaurant, Dish, CUISINE_CHOICES, CITY_CHOICES
from .models import Review
from .forms import ReviewForm
from orders.models import Order
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def home(request):
    new_restaurants = Restaurant.objects.filter(is_open=True).order_by('-created_at')[:6]

    best_restaurants = Restaurant.objects.annotate(avg_rating=Avg('reviews__rating')).filter(
        avg_rating__isnull=False).order_by('-avg_rating')[:4]

    popular_dishes = Dish.objects.annotate(sold=Sum('order_items__quantity')).order_by('-sold')[:8]

    return render(request, 'restaurants/home.html', {'new_restaurants': new_restaurants,
        'best_restaurants': best_restaurants,
        'popular_dishes': popular_dishes,
    })

def cuisine_list(request):
    cuisine_counts = Restaurant.objects.values(
        'cuisine'
    ).annotate(
        total=Count('id')
    )

    counts = {
        item['cuisine']: item['total']
        for item in cuisine_counts
    }

    cuisines = []

    for value, label in CUISINE_CHOICES:
        cuisines.append({
            'value': value,
            'label': label,
            'total': counts.get(value, 0),
        })

    return render(request, 'restaurants/cuisines.html', {
        'cuisines': cuisines,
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

    review_form = None
    can_review = False

    if request.user.is_authenticated:
        delivered_order = Order.objects.filter(
            customer=request.user,
            restaurants=restaurant,
            status='delivered'
        ).exists()

        already_reviewed = Review.objects.filter(
            restaurant=restaurant,
            author=request.user
        ).exists()

        if (
            request.user != restaurant.owner
            and delivered_order
            and not already_reviewed
        ):
            can_review = True
            review_form = ReviewForm()

    return render(request, 'restaurants/restaurant_detail.html', {
        'restaurant': restaurant,
        'dishes': dishes,
        'reviews': reviews,
        'rating': rating,
        'review_form': review_form,
        'can_review': can_review,
    })

@login_required
@require_POST
def review_create(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)

    if restaurant.owner == request.user:
        messages.error(request, 'Шумо ба тарабхонаи худ баҳо дода наметавонед.')
        return redirect('restaurant-detail', pk=pk)

    if Review.objects.filter(
        restaurant=restaurant,
        author=request.user
    ).exists():
        messages.error(request, 'Шумо аллакай ба ин тарабхона баҳо додаед.')
        return redirect('restaurant-detail', pk=pk)

    delivered_order = Order.objects.filter(
        customer=request.user,
        restaurants=restaurant,
        status='delivered'
    ).exists()

    if not delivered_order:
        messages.error(request, 'Барои баҳо додан аввал бояд фармоиш расонида шуда бошад.')
        return redirect('restaurant-detail', pk=pk)

    form = ReviewForm(request.POST)

    if form.is_valid():
        review = form.save(commit=False)
        review.author = request.user
        review.restaurant = restaurant
        review.save()

        messages.success(request, 'Шарҳи шумо илова шуд.')
    else:
        for error in form.errors.values():
            for message in error:
                messages.error(request, message)

    return redirect('restaurant-detail', pk=pk)


@login_required
@require_POST
def review_delete(request, pk):
    review = get_object_or_404(
        Review,
        pk=pk,
        author=request.user
    )

    restaurant_id = review.restaurant.pk
    review.delete()

    messages.success(request, 'Шарҳ нест карда шуд.')

    return redirect('restaurant-detail', pk=restaurant_id)


@login_required
def statistics(request):
    from orders.models import Order, OrderItem

    restaurants_count = Restaurant.objects.count()

    dishes_count = Dish.objects.count()

    delivered_orders = Order.objects.filter(status='delivered')

    delivered_count = delivered_orders.count()

    delivered_money = delivered_orders.aggregate(
        total=Sum('total')
    )['total'] or 0

    average_order = delivered_orders.aggregate(
        avg=Avg('total')
    )['avg'] or 0

    restaurants_by_cuisine = Restaurant.objects.values(
        'cuisine'
    ).annotate(
        total=Count('id')
    ).order_by('-total')

    restaurants_by_city = Restaurant.objects.values(
        'city'
    ).annotate(
        total=Count('id')
    ).order_by('-total')

    orders_by_status = Order.objects.values(
        'status'
    ).annotate(
        total=Count('id')
    ).order_by('-total')

    top_restaurants = Restaurant.objects.annotate(
        delivered_orders=Count(
            'orders',
            filter=Q(orders__status='delivered')
        )
    ).order_by('-delivered_orders')[:5]

    top_rated_restaurants = Restaurant.objects.annotate(
        average_rating=Avg('reviews__rating'),
        reviews_count=Count('reviews')
    ).filter(
        reviews_count__gt=0
    ).order_by('-average_rating')[:5]

    top_dishes = OrderItem.objects.values(
        'name'
    ).annotate(
        total=Sum('quantity')
    ).order_by('-total')[:5]
    return render(request, 'restaurants/statistics.html', {
        'restaurants_count': restaurants_count,
        'dishes_count': dishes_count,
        'delivered_count': delivered_count,
        'delivered_money': delivered_money,
        'average_order': average_order,
        'restaurants_by_cuisine': restaurants_by_cuisine,
        'restaurants_by_city': restaurants_by_city,
        'orders_by_status': orders_by_status,
        'top_restaurants': top_restaurants, 
        'top_rated_restaurants': top_rated_restaurants,
        'top_dishes': top_dishes,
    })