from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from .models import UserProfile, EmergencyContact
from django import forms

class SignUpForm(UserCreationForm):
    full_name = forms.CharField(max_length=255)
    phone_number = forms.CharField(max_length=20)

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                full_name=self.cleaned_data['full_name'],
                phone_number=self.cleaned_data['phone_number']
            )
        return user

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Redirect to login instead of auto-login
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})

@login_required
def profile(request):
    return render(request, 'accounts/profile.html')

@login_required
def add_contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        relationship = request.POST.get('relationship', '')
        method = request.POST.get('method')
        EmergencyContact.objects.create(
            user=request.user,
            name=name,
            phone_number=phone,
            relationship=relationship,
            preferred_method=method
        )
    return redirect('profile')

@login_required
def delete_contact(request, contact_id):
    contact = get_object_or_404(EmergencyContact, id=contact_id, user=request.user)
    contact.delete()
    return redirect('profile')

@login_required
def edit_profile(request):
    if request.method == 'POST':
        # Update user email
        request.user.email = request.POST.get('email', request.user.email)
        request.user.save()
        
        # Update profile
        profile = request.user.profile
        profile.full_name = request.POST.get('full_name', profile.full_name)
        profile.phone_number = request.POST.get('phone_number', profile.phone_number)
        profile.primary_location = request.POST.get('primary_location', profile.primary_location)
        # Handle checkbox if present (hidden input trick or check for key existence)
        # profile.is_visible_to_others = request.POST.get('share_location') == 'on' 
        profile.save()
        
        return redirect('profile')
    return redirect('profile')
