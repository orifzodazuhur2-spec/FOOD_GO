import secrets
from django.shortcuts import render, redirect,get_object_or_404
from .models import User, EmailCode
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.contrib.auth import login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .forms import ProfileForm

def send_code(user):
    code = str(secrets.randbelow(900000)+100000)
    EmailCode.objects.create(user=user, code=code)

    send_mail(
        'Тасдиқи почтаи электронӣ',
        f'Рамзи тасдиқи шумо: {code}',
        None,
        [user.email],
    )

def register(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if User.objects.filter(username=username).exists():
            error = 'Ин номи корбар аллакай истифода шудааст.'

        elif User.objects.filter(email__iexact=email).exists():
            error = 'Ин почтаи электронӣ аллакай сабт шудааст.'

        elif password != password2:
            error = 'Паролҳо бо ҳам мувофиқат намекунанд.'

        else:
            try:
                validate_password(password)
            except ValidationError as e:
                error = e.messages

        if not error:
            user = User(username=username, email=email, is_active=False)
            user.set_password(password)
            user.save()
            send_code(user)
            return redirect('verify-code', user.pk)
    
    return render(request, 'accounts/register.html', {'error': error})


def verify_code(request,pk):
    error = None
    user = get_object_or_404(User , pk=pk)
    if request.method == 'POST':
        code = request.POST.get('code')
        email_code = EmailCode.objects.filter(user=user, code=code).last()
        if email_code:
            user.is_active=True
            user.save()
            login(request, user)
            return redirect('login')
        else:
            error = 'Рамзи воридшуда нодуруст аст.'

    return render(request, 'accounts/verify_code.html', {'error': error,'user': user})

def resend_code(request, pk):
    user = get_object_or_404(User, pk=pk)
    send_code(user)

    return redirect('verify-code', pk=user.pk)

def user_login(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('profile')
        else:
            error = 'Номи корбар ё парол нодуруст аст.'

    return render(request, 'accounts/login.html', {'error': error})

def user_logout(request):
    if request.method == 'POST':
        auth_logout(request)
        return redirect('home')


def password_reset(request):
    error = None
    if request.method == 'POST':
        email = request.POST.get('email')

        user = User.objects.filter(email__iexact=email, is_active=True).first()

        if user:
            send_code(user)
            return redirect('password_reset_confirm', pk=user.pk)
        else:
            error = 'Бо ин почтаи электронӣ аккаунти фаъол ёфт нашуд.'

    return render(request, 'accounts/password_reset.html', {'error': error})

def password_reset_confirm(request, pk):
    user = get_object_or_404(User, pk=pk)
    error = None
    if request.method == 'POST':
        code = request.POST.get('code')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        email_code = EmailCode.objects.filter(user=user, code=code).last()

        if not email_code:
            error = 'Рамзи тасдиқ нодуруст аст.'

        elif password != password2:
            error = 'Паролҳо мувофиқат намекунанд.'

        else:
            try:
                validate_password(password, user)
                user.set_password(password)
                user.save()
                return redirect('login')
            except ValidationError as e:
                error = e.messages

    return render(request, 'accounts/password_reset_confirm.html', {'error': error})


@login_required
def profile(request):
    from orders.models import Order
    user = request.user
    orders_count = user.orders.count()
    spent = user.orders.filter(status='delivered').aggregate(total=Sum('total'))['total'] or 0

    restaurants_count = user.restaurants.count()
    earned = Order.objects.filter(restaurants__owner=user,status='delivered').aggregate(total=Sum('total'))['total'] or 0

    return render(request, 'accounts/profile.html', 
        {'orders_count': orders_count,'spent': spent,
         'restaurants_count': restaurants_count,
        'earned': earned,
    })


@login_required
def profile_edit(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)

    if form.is_valid():
        form.save()
        return redirect('profile')

    return render(request, 'accounts/profile_edit.html', {'form': form})