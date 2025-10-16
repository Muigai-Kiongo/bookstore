from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from store.models import Customer
from store.forms import CustomerForm, UserRegistrationForm

# Registration using UserRegistrationForm and CustomerForm (for contact info)
def signUp(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        customer_form = CustomerForm(request.POST)
        if user_form.is_valid() and customer_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()
            # create associated Customer
            customer = customer_form.save(commit=False)
            customer.user = user
            customer.save()
            login(request, user)
            messages.success(request, 'Registration successful. Welcome!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = UserRegistrationForm()
        customer_form = CustomerForm()

    context = {
        'user_form': user_form,
        'customer_form': customer_form,
        'title': 'Register'
    }
    return render(request, 'registration/register.html', context)

@login_required
def profile(request):
    user = request.user
    customer = get_object_or_404(Customer, user=user)
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST, instance=user)
        customer_form = CustomerForm(request.POST, instance=customer)
        # Only update username/email, not password here
        user_form.fields.pop('password')
        if user_form.is_valid() and customer_form.is_valid():
            user_form.save()
            customer_form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        user_form = UserRegistrationForm(instance=user)
        user_form.fields.pop('password')
        customer_form = CustomerForm(instance=customer)

    context = {
        'user_form': user_form,
        'customer_form': customer_form,
        'title': 'Profile'
    }
    return render(request, 'profile/profile.html', context)