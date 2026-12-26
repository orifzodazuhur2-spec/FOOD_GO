from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from restaurants.models import Dish
from .models import CartItem


@login_required
@require_POST
def cart_add(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    restaurant = dish.restaurant

    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        messages.error(request, 'Миқдор нодуруст аст.')
        return redirect('restaurant-detail', pk=restaurant.pk)

    if quantity < 1 or quantity > 20:
        messages.error(request, 'Миқдор бояд аз 1 то 20 бошад.')
        return redirect('restaurant-detail', pk=restaurant.pk)

    if not dish.is_available or not restaurant.is_open:
        messages.error(request, 'Ин хӯрок ҳоло дастрас нест.')
        return redirect('restaurant-detail', pk=restaurant.pk)

    if restaurant.owner == request.user:
        messages.error(request, 'Шумо аз тарабхонаи худ фармоиш дода наметавонед.')
        return redirect('restaurant-detail', pk=restaurant.pk)

    other_item = CartItem.objects.filter(
        user=request.user
    ).exclude(
        dish__restaurant=restaurant
    ).select_related('dish__restaurant').first()

    if other_item:
        messages.error(
            request,
            f"Дар сабади шумо таомҳои тарабхонаи {other_item.dish.restaurant.name} ҳастанд. Аввал сабадро холӣ кунед."
        )
        return redirect('restaurant-detail', pk=restaurant.pk)

    item, created = CartItem.objects.get_or_create(
        user=request.user,
        dish=dish,
        defaults={'quantity': quantity}
    )

    if not created:
        item.quantity += quantity
        item.save()

    messages.success(request, 'Хӯрок ба сабад илова шуд.')
    return redirect('restaurant-detail', pk=restaurant.pk)

@login_required
def cart(request):
    items = CartItem.objects.filter(
        user=request.user
    ).select_related(
        'dish',
        'dish__restaurant'
    )

    subtotal = sum(item.total() for item in items)

    restaurant = None
    delivery_price = 0
    total = subtotal

    if items.exists():
        restaurant = items.first().dish.restaurant
        delivery_price = restaurant.delivery_price
        total = subtotal + delivery_price
        min_order = restaurant.min_order if restaurant else 0
        remaining = max(min_order - subtotal, 0)
        can_checkout = bool(items.exists()) and remaining == 0
    return render(request, 'orders/cart.html', {
        'items': items,
        'restaurant': restaurant,
        'subtotal': subtotal,
        'delivery_price': delivery_price,
        'total': total,
        'min_order': min_order,
        'remaining': remaining,
        'can_checkout': can_checkout,
    })


@login_required
@require_POST
def cart_update(request, pk):
    item = get_object_or_404(
        CartItem,
        pk=pk,
        user=request.user
    )

    action = request.POST.get('action')

    if action == 'plus':
        item.quantity += 1
        item.save()

    elif action == 'minus':
        if item.quantity == 1:
            item.delete()
        else:
            item.quantity -= 1
            item.save()

    elif action == 'remove':
        item.delete()

    return redirect('cart')

