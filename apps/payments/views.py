from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Payment
from apps.orders.models import Order


@login_required
def process_payment(request, order_number):
    """Process payment for an order"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        # Create payment record
        payment = Payment.objects.create(
            order=order,
            amount=order.total_amount,
            payment_method=payment_method,
            status='pending',
        )
        
        # Here you would integrate with payment gateway
        # For now, we'll simulate a successful payment
        payment.status = 'completed'
        payment.save()
        
        # Update order status
        order.status = 'processing'
        order.save()
        
        return redirect('payments:payment_success', payment_id=payment.payment_id)
    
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
