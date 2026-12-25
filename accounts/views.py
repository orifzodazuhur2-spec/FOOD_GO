import secrets
from django.shortcuts import render, redirect
from .models import User, EmailCode
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail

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

            code = str(secrets.randbelow(900000) + 100000)
            EmailCode.objects.create(user=user, code=code)

        send_mail(
            subject='Тасдиқи почтаи электронӣ',
            message=f'Рамзи тасдиқи шумо: {code}',
            from_email=None,
            recipient_list=[email],
        )

        return redirect('verify_code', user.pk)
    
    return render(request, 'accounts/register.html', {'error': error})
