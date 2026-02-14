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
                
                # ========================================================================
                # PAYMENT PROCESSING - SECURITY CRITICAL SECTION
                # ========================================================================
                # 
                # CURRENT STATE: Simulated payment processing for development/testing
                # PRODUCTION REQUIREMENT: Replace with real payment gateway integration
                #
                # SECURITY REQUIREMENTS FOR GATEWAY INTEGRATION:
                # 1. Never store credit card numbers or sensitive payment data
                # 2. Use payment gateway's hosted payment pages or secure API
                # 3. Verify payment signatures/webhooks to prevent tampering
                # 4. Use HTTPS for all payment-related requests
                # 5. Implement idempotency keys to prevent duplicate charges
                # 6. Log all payment attempts for audit trail
                # 7. Handle payment failures gracefully (don't expose internal errors)
                #
                # RECOMMENDED GATEWAYS:
                # - Razorpay (India): https://razorpay.com/docs/
                # - Stripe (Global): https://stripe.com/docs
                # - PayPal: https://developer.paypal.com/docs/
                #
                # INTEGRATION PATTERN:
                # 1. Create payment record with status='pending'
                # 2. Redirect user to gateway payment page (or use gateway's JS SDK)
                # 3. Gateway processes payment and redirects to callback URL
                # 4. Webhook handler verifies signature and updates payment status
                # 5. Never auto-approve payments in production
                #
                # ========================================================================
                
                if payment_method == 'cod':
                    # Cash on Delivery: Payment collected on delivery, order can proceed
                    payment.status = 'pending'
                    payment.save()
                    order.status = 'processing'
                    order.save()
                    messages.success(request, 'Order placed successfully! Payment will be collected on delivery.')
                else:
                    # ⚠️ DEVELOPMENT ONLY: Auto-approve payment for testing
                    # ⚠️ REMOVE THIS IN PRODUCTION - Replace with gateway redirect
                    # 
                    # In production, this should:
                    # 1. Redirect to payment gateway (Razorpay/Stripe/PayPal)
                    # 2. Gateway handles payment securely
                    # 3. Gateway redirects back to payment_success/failed URLs
                    # 4. Webhook handler updates payment status atomically
                    #
                    # Example (Razorpay):
                    #   client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
                    #   payment_data = client.order.create({'amount': int(order.total_amount * 100), 'currency': 'INR'})
                    #   return redirect_to_gateway(payment_data['id'])
                    #
                    # Example (Stripe):
                    #   session = stripe.checkout.Session.create(...)
                    #   return redirect(session.url)
                    #
                    payment.status = 'completed'  # ⚠️ REMOVE IN PRODUCTION
                    payment.save()
                    order.status = 'processing'
                    order.save()
                    messages.warning(request, '⚠️ Payment simulation active. Replace with real gateway in production.')
            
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
