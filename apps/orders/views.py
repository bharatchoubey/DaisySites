import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods, require_POST
from django.contrib import messages
from django.db import transaction, IntegrityError
from django.db.models import F
from decimal import Decimal
from .models import Order, OrderItem
from .forms import OrderForm
from apps.cart.models import Cart, SiteSettings
from apps.products.models import Product

logger = logging.getLogger(__name__)

# Order statuses that allow cancellation
CANCELLABLE_STATUSES = {'pending'}


@login_required
def order_list(request):
    """Display user's order history"""
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    """Display order details"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
@require_http_methods(["GET", "POST"])
def create_order(request):
    """Create order from cart with validated input and stock checks"""
    cart = get_object_or_404(Cart, user=request.user)
    
    if not cart.items.exists():
        messages.error(request, 'Your cart is empty')
        return redirect('cart:cart_detail')
    
    site_settings = SiteSettings.get_settings()
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        
        if not form.is_valid():
            # Collect all form errors and display them
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
            return render(request, 'orders/create_order.html', {
                'cart': cart,
                'site_settings': site_settings
            })
        
        # Use atomic transaction to prevent partial order creation
        try:
            with transaction.atomic():
                # Fetch cart items once and reuse (prevent TOCTOU between validation and creation)
                cart_items = list(cart.items.select_related('product').all())
                
                # Verify stock availability for all items
                stock_errors = []
                for cart_item in cart_items:
                    if not cart_item.product.is_active:
                        stock_errors.append(f'{cart_item.product.name} is no longer available.')
                    elif cart_item.product.stock < cart_item.quantity:
                        if cart_item.product.stock == 0:
                            stock_errors.append(f'{cart_item.product.name} is out of stock.')
                        else:
                            stock_errors.append(
                                f'{cart_item.product.name}: only {cart_item.product.stock} available (you have {cart_item.quantity} in cart).'
                            )
                
                if stock_errors:
                    for error in stock_errors:
                        messages.error(request, error)
                    return render(request, 'orders/create_order.html', {
                        'cart': cart,
                        'site_settings': site_settings
                    })
                
                # Get validated form data
                data = form.cleaned_data
                delivery_option = data['delivery']
                
                # Calculate shipping fee based on delivery option
                if delivery_option == 'express':
                    shipping_fee = site_settings.express_delivery_fee if site_settings.express_delivery_fee else Decimal('0.00')
                else:
                    shipping_fee = cart.shipping_fee
                
                cart_subtotal = cart.total_price
                grand_total = cart_subtotal + shipping_fee
                
                # Create order with validated data
                order = Order.objects.create(
                    user=request.user,
                    full_name=data['full_name'],
                    email=data['email'],
                    phone=data['phone'],
                    address=data['address'],
                    city=data['city'],
                    state=data['state'],
                    postal_code=data['postal_code'],
                    country=data['country'],
                    subtotal=cart_subtotal,
                    shipping_fee=shipping_fee,
                    delivery_type=delivery_option,
                    total_amount=grand_total,
                    notes=data.get('notes', ''),
                )
                
                # Create order items and atomically decrement stock using F() expression
                # F() prevents race conditions by doing UPDATE ... SET stock = stock - N WHERE stock >= N
                for cart_item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=cart_item.product,
                        quantity=cart_item.quantity,
                        price=cart_item.product.get_price,
                    )
                    # Atomic stock decrement - safe under concurrent access
                    updated = Product.objects.filter(
                        pk=cart_item.product.pk,
                        stock__gte=cart_item.quantity
                    ).update(stock=F('stock') - cart_item.quantity)
                    
                    if updated == 0:
                        # Stock was modified by another transaction between check and decrement
                        raise ValueError(f'Insufficient stock for {cart_item.product.name}. Please try again.')
                
                # Clear cart
                cart.items.all().delete()
            
            messages.success(request, f'Order {order.order_number} created successfully')
            return redirect('orders:order_detail', order_number=order.order_number)
        
        except ValueError as e:
            messages.error(request, str(e))
            return render(request, 'orders/create_order.html', {
                'cart': cart,
                'site_settings': site_settings
            })
        except (IntegrityError, Exception) as e:
            logger.exception('Order creation failed for user %s: %s', request.user.username, str(e))
            messages.error(request, 'An error occurred while creating your order. Please try again.')
            return render(request, 'orders/create_order.html', {
                'cart': cart,
                'site_settings': site_settings
            })
    
    return render(request, 'orders/create_order.html', {
        'cart': cart,
        'site_settings': site_settings
    })


@login_required
@require_POST
def cancel_order(request, order_number):
    """Cancel a pending order and restore stock. POST only."""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    if order.status not in CANCELLABLE_STATUSES:
        messages.error(request, f'This order cannot be cancelled. Current status: {order.get_status_display()}.')
        return redirect('orders:order_detail', order_number=order.order_number)
    
    try:
        with transaction.atomic():
            # Restore stock for each order item
            for item in order.items.select_related('product').all():
                Product.objects.filter(pk=item.product.pk).update(
                    stock=F('stock') + item.quantity
                )
            
            # Mark order as cancelled
            order.status = 'cancelled'
            order.save(update_fields=['status'])
            
            # Also cancel any pending payment
            if hasattr(order, 'payment') and order.payment and order.payment.status == 'pending':
                order.payment.status = 'failed'
                order.payment.save(update_fields=['status'])
        
        messages.success(request, f'Order {order.order_number} has been cancelled. Stock has been restored.')
    except Exception as e:
        logger.exception('Order cancellation failed for %s: %s', order.order_number, str(e))
        messages.error(request, 'An error occurred while cancelling the order. Please try again.')
    
    return redirect('orders:order_detail', order_number=order.order_number)
