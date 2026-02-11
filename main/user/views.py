from django.shortcuts import render, redirect
from django.contrib import messages
from .models import USER
from django.contrib.auth import authenticate, login, logout

# Create your views here.

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

      
        user = authenticate(request, username=email, password=password)
        if user is None:
            # Try to find user by email and authenticate with username
            try:
                user_obj = USER.objects.get(email=email)
                user = authenticate(request, username=user_obj.username, password=password)
            except USER.DoesNotExist:
                pass
              
        if user is not None:
            login(request, user)
          
            # LoginAttempt.objects.create(email=email, ip_address=ip_address, success=True)
            messages.success(request, 'Login successful!')
            return redirect('homepage')
        else:
            # LoginAttempt.objects.create(email=email, ip_address=ip_address, success=False)
            messages.error(request, 'Invalid email or password.')

    # Generate captcha for GET request or failed POST
    # captcha_question, captcha_answer = generate_captcha()
    # request.session['captcha_answer'] = captcha_answer

    return render(request, 'authentication/login.html')
