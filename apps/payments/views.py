from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib import messages
from django.db import transaction, IntegrityError
from .models import Payment
from apps.orders.models import Order

# Valid payment methods (must match model choices)
VALID_PAYMENT_METHODS = {'card', 'paypal', 'cod'}

# Order statuses that allow payment
PAYABLE_STATUSES = {'pending'}


@login_required
@require_http_methods(["GET", "POST"])
def process_payment(request, order_number):
    """Process payment for an order"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    # Check if order status allows payment
    if order.status not in PAYABLE_STATUSES:
        messages.error(request, f'This order cannot be paid. Current status: {order.get_status_display()}.')
        return redirect('orders:order_detail', order_number=order.order_number)
    
    # Check if payment already exists for this order
    if hasattr(order, 'payment') and order.payment is not None:
        existing_payment = order.payment
        if existing_payment.status == 'completed':
            messages.info(request, 'Payment has already been completed for this order.')
            return redirect('payments:payment_success', payment_id=existing_payment.payment_id)
        elif existing_payment.status == 'pending':
            messages.info(request, 'A payment is already being processed for this order.')
            return redirect('orders:order_detail', order_number=order.order_number)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', '')
        
        # Validate payment method
        if payment_method not in VALID_PAYMENT_METHODS:
            messages.error(request, 'Invalid payment method selected.')
            return render(request, 'payments/process_payment.html', {'order': order})
        
        # Atomic transaction: payment creation + order status update
        try:
            with transaction.atomic():
                # Double-check no active payment exists (exclude failed — allow retry)
                if Payment.objects.filter(order=order).exclude(status='failed').exists():
                    messages.error(request, 'Payment already exists for this order.')
                    return redirect('orders:order_detail', order_number=order.order_number)
                
                # Delete any previous failed payment to allow fresh retry
                Payment.objects.filter(order=order, status='failed').delete()
                
                # Create payment record
                payment = Payment.objects.create(
                    order=order,
                    amount=order.total_amount,
                    payment_method=payment_method,
                    status='pending',
                )
                
                # TODO: Integrate with actual payment gateway (Razorpay, Stripe, etc.)
                # For now, simulate payment based on method:
                # - COD: Mark as pending (payment collected on delivery)
                # - Card/PayPal: In production, redirect to gateway; for now, simulate success
                if payment_method == 'cod':
                    payment.status = 'pending'
                    payment.save()
                    order.status = 'processing'
                    order.save()
                    messages.success(request, 'Order placed successfully! Payment will be collected on delivery.')
                else:
                    # IMPORTANT: In production, replace this with actual gateway integration.
                    # The gateway callback should update payment status, NOT this view.
                    payment.status = 'completed'
                    payment.save()
                    order.status = 'processing'
                    order.save()
            
            return redirect('payments:payment_success', payment_id=payment.payment_id)
        
        except IntegrityError:
            messages.error(request, 'Payment already exists for this order.')
            return redirect('orders:order_detail', order_number=order.order_number)
    
    return render(request, 'payments/process_payment.html', {'order': order})


@login_required
def payment_success(request, payment_id):
    """Payment success page"""
    payment = get_object_or_404(Payment, payment_id=payment_id, order__user=request.user)
    return render(request, 'payments/payment_success.html', {'payment': payment})


@login_required
def payment_failed(request, payment_id):
    """Payment failed page"""
    payment = get_object_or_404(Payment, payment_id=payment_id, order__user=request.user)
    return render(request, 'payments/payment_failed.html', {'payment': payment})
