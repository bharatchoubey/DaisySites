from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme
from .models import User
from apps.cart.cache_utils import safe_cache_get, safe_cache_set, safe_cache_delete

# Rate limit settings
LOGIN_RATE_LIMIT = 5  # Max attempts
LOGIN_RATE_WINDOW = 300  # 5 minutes in seconds
REGISTER_RATE_LIMIT = 3  # Max registrations
REGISTER_RATE_WINDOW = 3600  # 1 hour in seconds


def _get_client_ip(request):
    """Get client IP - uses REMOTE_ADDR (set by the web server, not spoofable).
    If behind a reverse proxy (nginx/LB), configure the proxy to set REMOTE_ADDR
    or use the rightmost (proxy-appended) IP from X-Forwarded-For."""
    # REMOTE_ADDR is set by the web server and cannot be spoofed by the client
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def _is_rate_limited(key, max_attempts, window_seconds):
    """
    Check if the given key has exceeded rate limit.
    Returns (is_limited, attempts_remaining)
    Safe against cache corruption - defaults to allowing access if cache fails.
    """
    attempts = safe_cache_get(key, 0)
    if attempts >= max_attempts:
        return True, 0
    return False, max_attempts - attempts


def _increment_rate(key, window_seconds):
    """
    Increment the rate counter for the given key.
    Safe against cache corruption - fails gracefully if cache unavailable.
    """
    attempts = safe_cache_get(key, 0)
    safe_cache_set(key, attempts + 1, window_seconds)


def register(request):
    """User registration view with validation and rate limiting"""
    if request.user.is_authenticated:
        return redirect('products:home')
    
    if request.method == 'POST':
        # Rate limit by IP
        ip = _get_client_ip(request)
        rate_key = f'register_rate_{ip}'
        is_limited, _ = _is_rate_limited(rate_key, REGISTER_RATE_LIMIT, REGISTER_RATE_WINDOW)
        if is_limited:
            messages.error(request, 'Too many registration attempts. Please try again later.')
            return render(request, 'accounts/register.html')
        
        username = (request.POST.get('username') or '').strip()
        email = (request.POST.get('email') or '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        first_name = (request.POST.get('first_name') or '').strip()
        last_name = (request.POST.get('last_name') or '').strip()
        phone_number = (request.POST.get('phone_number') or '').strip()
        
        # Validate required fields
        if not username or not email or not password1 or not password2:
            messages.error(request, 'All required fields must be filled.')
            return render(request, 'accounts/register.html')
        
        # Validate username length and characters
        if len(username) < 3 or len(username) > 30:
            messages.error(request, 'Username must be between 3 and 30 characters.')
            return render(request, 'accounts/register.html')
        
        if not username.isalnum() and not all(c.isalnum() or c in '_-.' for c in username):
            messages.error(request, 'Username can only contain letters, numbers, underscores, hyphens, and dots.')
            return render(request, 'accounts/register.html')
        
        # Validate email format
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, 'Please enter a valid email address.')
            return render(request, 'accounts/register.html')
        
        # Validate password match
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/register.html')
        
        # Validate password strength using Django's built-in validators
        try:
            # Create a temporary user object for password validation context
            temp_user = User(username=username, email=email)
            validate_password(password1, user=temp_user)
        except ValidationError as e:
            for error in e.messages:
                messages.error(request, error)
            return render(request, 'accounts/register.html')
        
        # Check uniqueness
        if User.objects.filter(username__iexact=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'accounts/register.html')
        
        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'accounts/register.html')
        
        # Validate phone number if provided
        if phone_number:
            import re
            digits = re.sub(r'[\s\-\(\)\+]', '', phone_number)
            if not digits.isdigit() or len(digits) < 10:
                messages.error(request, 'Please enter a valid phone number (at least 10 digits).')
                return render(request, 'accounts/register.html')
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number
        )
        
        # Increment rate counter
        _increment_rate(rate_key, REGISTER_RATE_WINDOW)
        
        # Regenerate session ID to prevent session fixation attacks
        request.session.cycle_key()
        
        login(request, user)
        messages.success(request, 'Account created successfully! Welcome to DaisySites.')
        return redirect('products:home')
    
    return render(request, 'accounts/register.html')


def login_view(request):
    """User login view with rate limiting"""
    if request.user.is_authenticated:
        return redirect('products:home')
    
    if request.method == 'POST':
        # Rate limit by IP
        ip = _get_client_ip(request)
        rate_key = f'login_rate_{ip}'
        is_limited, _ = _is_rate_limited(rate_key, LOGIN_RATE_LIMIT, LOGIN_RATE_WINDOW)
        if is_limited:
            messages.error(request, 'Too many login attempts. Please try again in 5 minutes.')
            return render(request, 'accounts/login.html')
        
        username = (request.POST.get('username') or '').strip()
        password = request.POST.get('password', '')
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
            return render(request, 'accounts/login.html')
        
        user = authenticate(request, username=username, password=password)
        if user:
            # Reset rate limit on successful login
            safe_cache_delete(rate_key)
            
            # Regenerate session ID to prevent session fixation attacks
            # This ensures the session ID changes after login, preventing attackers
            # from hijacking sessions by setting a known session ID before login
            request.session.cycle_key()
            
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            # Validate the 'next' URL to prevent open redirect attacks
            next_url = request.POST.get('next') or request.GET.get('next', '')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
                return redirect(next_url)
            return redirect('products:home')
        else:
            # Increment rate counter on failed login
            _increment_rate(rate_key, LOGIN_RATE_WINDOW)
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')


@require_POST
@login_required
def logout_view(request):
    """User logout view - POST only to prevent CSRF attacks"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('products:home')


@login_required
def profile(request):
    """User profile view with email uniqueness check"""
    if request.method == 'POST':
        user = request.user
        new_email = (request.POST.get('email') or user.email).strip()
        
        # Check email uniqueness (exclude current user)
        if new_email != user.email and User.objects.filter(email__iexact=new_email).exclude(pk=user.pk).exists():
            messages.error(request, 'This email is already in use by another account.')
            return redirect('accounts:profile')
        
        # Validate email format
        try:
            validate_email(new_email)
        except ValidationError:
            messages.error(request, 'Please enter a valid email address.')
            return redirect('accounts:profile')
        
        user.first_name = (request.POST.get('first_name') or '').strip()
        user.last_name = (request.POST.get('last_name') or '').strip()
        user.email = new_email
        user.phone_number = (request.POST.get('phone_number') or '').strip()
        user.address = (request.POST.get('address') or '').strip()
        user.city = (request.POST.get('city') or '').strip()
        user.state = (request.POST.get('state') or '').strip()
        user.postal_code = (request.POST.get('postal_code') or '').strip()
        user.country = (request.POST.get('country') or '').strip()
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('accounts:profile')
    
    return render(request, 'accounts/profile.html')
