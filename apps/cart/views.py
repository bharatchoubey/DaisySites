import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.http import JsonResponse
from .models import Cart, CartItem
from apps.products.models import Product

logger = logging.getLogger(__name__)

# Max quantity per item in cart
MAX_QTY = 10


@login_required
def cart_detail(request):
    """Display cart contents"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart/cart_detail.html', {'cart': cart})


@require_POST
def add_to_cart(request, product_id):
    """Add product to cart - supports AJAX and regular requests. POST only."""
    # Check if AJAX request
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    
    # Check authentication
    if not request.user.is_authenticated:
        if is_ajax:
            return JsonResponse({
                'success': False,
                'error': 'login_required',
                'message': 'Please login to add items to cart'
            }, status=401)
        else:
            return redirect('accounts:login')
    
    try:
        product = Product.objects.get(id=product_id, is_active=True)
    except Product.DoesNotExist:
        if is_ajax:
            return JsonResponse({
                'success': False,
                'error': 'not_found',
                'message': 'Product not found or unavailable'
            }, status=404)
        else:
            messages.error(request, 'Product not found or unavailable.')
            return redirect('products:product_list')
    
    # Check stock availability
    if product.stock <= 0:
        if is_ajax:
            return JsonResponse({
                'success': False,
                'error': 'out_of_stock',
                'message': f'{product.name} is out of stock'
            }, status=400)
        else:
            messages.error(request, f'{product.name} is out of stock.')
            return redirect('products:product_list')
    
    try:
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        # Safely parse quantity
        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            quantity = 1
        
        cart_item, item_created = CartItem.objects.get_or_create(cart=cart, product=product)
        
        if is_ajax:
            # Handle AJAX request with positive/negative quantity
            new_quantity = cart_item.quantity + quantity if not item_created else quantity
            
            if new_quantity <= 0:
                # Remove item from cart
                cart_item.delete()
                message = f'{product.name} removed from cart'
            else:
                # Limit to max allowed and available stock
                cart_item.quantity = min(new_quantity, MAX_QTY, product.stock)
                cart_item.save()
                message = f'{product.name} - Qty: {cart_item.quantity}'
            
            cart_count = cart.total_items
            return JsonResponse({
                'success': True,
                'cart_count': cart_count,
                'message': message
            })
        else:
            # Regular form submission
            if not item_created:
                cart_item.quantity = min(cart_item.quantity + 1, MAX_QTY, product.stock)
                cart_item.save()
            
            messages.success(request, f'{product.name} added to cart')
            return redirect('cart:cart_detail')
    
    except Exception as e:
        logger.exception('Error adding product %s to cart for user %s: %s', product_id, request.user, str(e))
        if is_ajax:
            return JsonResponse({
                'success': False,
                'error': 'server_error',
                'message': 'An unexpected error occurred. Please try again.'
            }, status=500)
        else:
            messages.error(request, 'Error adding to cart')
            return redirect('products:product_list')


@login_required
@require_POST
def update_cart(request, item_id):
    """Update cart item quantity. POST only."""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    
    action = request.POST.get('action')
    
    if action == 'increase':
        if cart_item.quantity < min(MAX_QTY, cart_item.product.stock):
            cart_item.quantity += 1
            cart_item.save()
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    else:
        # Direct quantity update
        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            quantity = 1
        
        if quantity > 0:
            cart_item.quantity = min(quantity, MAX_QTY, cart_item.product.stock)
            cart_item.save()
        else:
            cart_item.delete()
    
    return redirect('cart:cart_detail')


@login_required
@require_POST
def remove_from_cart(request, item_id):
    """Remove item from cart. POST only."""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart')
    return redirect('cart:cart_detail')
