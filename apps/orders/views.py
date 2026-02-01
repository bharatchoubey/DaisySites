from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from decimal import Decimal
from .models import Order, OrderItem
from apps.cart.models import Cart, SiteSettings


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
def create_order(request):
    """Create order from cart"""
    cart = get_object_or_404(Cart, user=request.user)
    
    if not cart.items.exists():
        messages.error(request, 'Your cart is empty')
        return redirect('cart:cart_detail')
    
    if request.method == 'POST':
        # Get delivery option
        delivery_option = request.POST.get('delivery', 'standard')
        site_settings = SiteSettings.get_settings()
        
        # Calculate shipping fee based on delivery option
        if delivery_option == 'express':
            # For express delivery: ALWAYS charge flat express_delivery_fee (NO threshold check)
            # Express delivery fee is charged regardless of order amount
            shipping_fee = site_settings.express_delivery_fee if site_settings.express_delivery_fee else Decimal('0.00')
        else:
            # For standard delivery: Use threshold logic
            # Free if order >= threshold, otherwise charge standard shipping_fee
            shipping_fee = cart.shipping_fee
        
        # Calculate grand total with appropriate shipping
        grand_total = cart.total_price + shipping_fee
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            full_name=request.POST.get('full_name'),
            email=request.POST.get('email'),
            phone=request.POST.get('phone'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
            postal_code=request.POST.get('postal_code'),
            country=request.POST.get('country', 'India'),  # Default to India if not provided
            subtotal=cart.total_price,  # Subtotal before shipping
            shipping_fee=shipping_fee,  # Shipping/delivery charges
            delivery_type=delivery_option,  # 'standard' or 'express'
            total_amount=grand_total,  # Include shipping fee (standard or express)
            notes=request.POST.get('notes', ''),
        )
        
        # Create order items from cart
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.get_price,
            )
        
        # Clear cart
        cart.items.all().delete()
        
        messages.success(request, f'Order {order.order_number} created successfully')
        return redirect('orders:order_detail', order_number=order.order_number)
    
    # Get site settings for express delivery fee
    site_settings = SiteSettings.get_settings()
    return render(request, 'orders/create_order.html', {
        'cart': cart,
        'site_settings': site_settings
    })
