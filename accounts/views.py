from django.contrib import messages
from django.contrib.auth import login,logout,authenticate,update_session_auth_hash
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import render,redirect
from .forms import SignUpForm
from .models import Profile

def signup_view(request):
    if request.user.is_authenticated: return redirect('catalog:dashboard')
    form=SignUpForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        user=form.save(); login(request,user); messages.success(request,'Your account has been created.'); return redirect('catalog:dashboard')
    return render(request,'accounts/signup.html',{'form':form})

def login_view(request):
    if request.user.is_authenticated: return redirect('catalog:dashboard')
    if request.method=='POST':
        email=request.POST.get('email','').strip().lower(); password=request.POST.get('password','')
        from django.contrib.auth import get_user_model
        User=get_user_model(); u=User.objects.filter(email__iexact=email).first()
        user=authenticate(request,username=u.username,password=password) if u else None
        if user:
            login(request,user)
            next_url=request.GET.get('next','')
            # Sirf apni hi site ke andar redirect karo (open redirect se bachao)
            if next_url and url_has_allowed_host_and_scheme(next_url,allowed_hosts={request.get_host()},require_https=request.is_secure()):
                return redirect(next_url)
            return redirect('catalog:dashboard')
        messages.error(request,'Invalid email or password.')
    return render(request,'accounts/login.html')

def logout_view(request):
    if request.method=='POST': logout(request)
    return redirect('catalog:dashboard')

@login_required
def profile_view(request):
    profile,_=Profile.objects.get_or_create(user=request.user)
    if request.method=='POST':
        action=request.POST.get('action')
        if action=='name':
            request.user.first_name=request.POST.get('name','').strip()[:30]
            if request.user.first_name: request.user.save(update_fields=['first_name']); messages.success(request,'Name updated.')
            else: messages.error(request,'Name cannot be empty.')
        elif action=='password':
            form=PasswordChangeForm(request.user,request.POST)
            if form.is_valid(): form.save(); update_session_auth_hash(request,request.user); messages.success(request,'Password changed successfully.')
            else:
                for errors in form.errors.values():
                    for error in errors: messages.error(request,error)
        return redirect('accounts:profile')
    return render(request,'accounts/profile.html',{'profile':profile})
