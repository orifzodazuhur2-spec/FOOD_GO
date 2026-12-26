from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from restaurants.models import Dish
from .models import CartItem, Order, OrderItem
from .forms import OrderForm
from django.db import transaction
from django.http import Http404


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
    min_order = 0

    if items.exists():
        restaurant = items.first().dish.restaurant
        delivery_price = restaurant.delivery_price
        min_order = restaurant.min_order
        total = subtotal + delivery_price

    remaining = max(min_order - subtotal, 0)
    can_checkout = items.exists() and remaining == 0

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

@login_required
def checkout(request):
    items = CartItem.objects.filter(
        user=request.user
    ).select_related('dish', 'dish__restaurant')

    if not items.exists():
        messages.error(request, 'Сабади шумо холӣ аст.')
        return redirect('cart')

    restaurant = items.first().dish.restaurant
    subtotal = sum(item.total() for item in items)

    if not restaurant.is_open:
        messages.error(request, 'Тарабхона ҳоло баста аст.')
        return redirect('cart')

    if subtotal < restaurant.min_order:
        messages.error(request, 'Маблағи фармоиш ба ҳадди ақал нарасидааст.')
        return redirect('cart')

    form = OrderForm(
        request.POST or None,
        initial={'phone': request.user.phone}
    )

    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            order = form.save(commit=False)
            order.customer = request.user
            order.restaurants = restaurant
            order.delivery_price = restaurant.delivery_price
            order.total = subtotal + restaurant.delivery_price
            order.save()

            for item in items:
                OrderItem.objects.create(
                    order=order,
                    dish=item.dish,
                    name=item.dish.name,
                    price=item.dish.price,
                    quantity=item.quantity,
                )

            items.delete()

        return redirect('order-detail', pk=order.pk)

    return render(request, 'orders/checkout.html', {
        'form': form,
        'items': items,
        'restaurant': restaurant,
        'subtotal': subtotal,
        'delivery_price': restaurant.delivery_price,
        'total': subtotal + restaurant.delivery_price,
    })


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('restaurants', 'customer'),pk=pk)

    if request.user != order.customer and request.user != order.restaurants.owner:
        raise Http404

    items = order.items.all()

    return render(request, 'orders/order_detail.html', {
        'order': order,
        'items': items,
    })

@login_required
def my_orders(request):
    orders = Order.objects.filter(
        customer=request.user
    ).select_related('restaurants')

    status = request.GET.get('status')

    if status in ['new', 'cooking', 'on_the_way', 'delivered', 'cancelled']:
        orders = orders.filter(status=status)

    return render(request, 'orders/my_orders.html', {
        'orders': orders,
        'status': status,
    })


@login_required
def restaurant_orders(request):
    orders = Order.objects.filter(
        restaurants__owner=request.user
    ).select_related('restaurants', 'customer')

    status = request.GET.get('status')

    if status in ['new', 'cooking', 'on_the_way', 'delivered', 'cancelled']:
        orders = orders.filter(status=status)

    return render(request, 'orders/restaurant_orders.html', {
        'orders': orders,
        'status': status,
    })

@login_required
@require_POST
def order_status(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('restaurants', 'customer'),
        pk=pk
    )

    new_status = request.POST.get('status')

    if request.user == order.restaurants.owner:
        allowed = {
            'new': ['cooking', 'cancelled'],
            'cooking': ['on_the_way'],
            'on_the_way': ['delivered'],
        }

    elif request.user == order.customer:
        allowed = {
            'new': ['cancelled'],
        }

    else:
        raise Http404

    if new_status not in allowed.get(order.status, []):
        messages.error(request, 'Ин тағйир додани вазъият иҷозат нест.')
        return redirect('order-detail', pk=order.pk)

    order.status = new_status
    order.save()

    messages.success(request, 'Вазъияти фармоиш тағйир ёфт.')

    return redirect('order-detail', pk=order.pk)