# Payment Gateway Integration Guide

## ⚠️ CRITICAL: Current Implementation is for Development Only

The current payment processing in `apps/payments/views.py` **simulates** payment approval for testing purposes. **This must be replaced with real payment gateway integration before production deployment.**

---

## Security Requirements

### 1. Never Store Sensitive Payment Data
- ❌ **NEVER** store credit card numbers, CVV, or full card details
- ❌ **NEVER** log payment card information
- ✅ Use payment gateway's secure tokenization
- ✅ Store only payment IDs and transaction references

### 2. Use Secure Payment Methods
- ✅ Use payment gateway's hosted payment pages (redirect to gateway)
- ✅ Or use gateway's JavaScript SDK with PCI-compliant handling
- ✅ **NEVER** collect card details directly in your forms

### 3. Verify Payment Signatures/Webhooks
- ✅ Always verify webhook signatures from payment gateway
- ✅ Use HMAC signatures or gateway-provided verification methods
- ✅ Reject unsigned or invalid webhook requests

### 4. Implement Idempotency
- ✅ Use idempotency keys to prevent duplicate charges
- ✅ Check for existing payments before processing
- ✅ Handle race conditions with atomic transactions

### 5. Secure Communication
- ✅ Use HTTPS for all payment-related endpoints
- ✅ Verify SSL certificates when calling gateway APIs
- ✅ Use secure webhook endpoints (verify source IP if possible)

### 6. Error Handling
- ✅ Don't expose internal errors to users
- ✅ Log payment failures securely (without sensitive data)
- ✅ Provide user-friendly error messages
- ✅ Handle gateway timeouts gracefully

---

## Recommended Payment Gateways

### For India: Razorpay
- **Documentation:** https://razorpay.com/docs/
- **Features:** Cards, UPI, Netbanking, Wallets, EMI
- **Integration:** REST API + Webhooks
- **Security:** PCI-DSS Level 1 compliant

### Global: Stripe
- **Documentation:** https://stripe.com/docs
- **Features:** Cards, Apple Pay, Google Pay, SEPA, etc.
- **Integration:** Checkout Session API + Webhooks
- **Security:** PCI-DSS Level 1 compliant

### Alternative: PayPal
- **Documentation:** https://developer.paypal.com/docs/
- **Features:** PayPal accounts, Credit Cards
- **Integration:** PayPal SDK + Webhooks

---

## Integration Pattern

### Step 1: Create Payment Record
```python
# In process_payment view
payment = Payment.objects.create(
    order=order,
    amount=order.total_amount,
    payment_method=payment_method,
    status='pending',  # Always start as pending
)
```

### Step 2: Redirect to Gateway
```python
# Example: Razorpay
import razorpay
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

order_data = {
    'amount': int(order.total_amount * 100),  # Amount in paise
    'currency': 'INR',
    'receipt': order.order_number,
    'notes': {
        'order_id': order.id,
        'payment_id': payment.payment_id,
    }
}
razorpay_order = client.order.create(order_data)

# Store razorpay_order_id in payment record
payment.gateway_order_id = razorpay_order['id']
payment.save()

# Redirect to Razorpay checkout
return redirect(f"https://checkout.razorpay.com/v1/checkout.js?key={settings.RAZORPAY_KEY_ID}&order_id={razorpay_order['id']}")
```

### Step 3: Handle Gateway Callback
```python
# In payment_success view (after gateway redirect)
@login_required
def payment_success(request, payment_id):
    payment = get_object_or_404(Payment, payment_id=payment_id, order__user=request.user)
    
    # Verify payment with gateway
    razorpay_payment_id = request.GET.get('razorpay_payment_id')
    razorpay_order_id = request.GET.get('razorpay_order_id')
    razorpay_signature = request.GET.get('razorpay_signature')
    
    # Verify signature
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    params = {
        'razorpay_order_id': razorpay_order_id,
        'razorpay_payment_id': razorpay_payment_id,
        'razorpay_signature': razorpay_signature,
    }
    
    try:
        client.utility.verify_payment_signature(params)
        # Payment verified - update status atomically
        with transaction.atomic():
            payment.status = 'completed'
            payment.gateway_payment_id = razorpay_payment_id
            payment.save()
            payment.order.status = 'processing'
            payment.order.save()
        return render(request, 'payments/payment_success.html', {'payment': payment})
    except razorpay.errors.SignatureVerificationError:
        # Invalid signature - potential tampering
        payment.status = 'failed'
        payment.save()
        messages.error(request, 'Payment verification failed.')
        return redirect('payments:payment_failed', payment_id=payment.payment_id)
```

### Step 4: Webhook Handler (Recommended)
```python
# apps/payments/webhooks.py
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.http import HttpResponse
import hmac
import hashlib
import json

@csrf_exempt  # Webhooks come from external source
@require_POST
def razorpay_webhook(request):
    """Handle Razorpay webhook events"""
    webhook_secret = settings.RAZORPAY_WEBHOOK_SECRET
    received_signature = request.headers.get('X-Razorpay-Signature')
    
    # Verify webhook signature
    expected_signature = hmac.new(
        webhook_secret.encode(),
        request.body,
        hashlib.sha256
    ).hexdigest()
    
    if not hmac.compare_digest(received_signature, expected_signature):
        return HttpResponse('Invalid signature', status=400)
    
    payload = json.loads(request.body)
    event = payload.get('event')
    
    if event == 'payment.captured':
        payment_id = payload['payload']['payment']['entity']['id']
        order_id = payload['payload']['payment']['entity']['order_id']
        
        # Find payment record
        try:
            payment = Payment.objects.get(gateway_payment_id=payment_id)
            with transaction.atomic():
                payment.status = 'completed'
                payment.save()
                payment.order.status = 'processing'
                payment.order.save()
        except Payment.DoesNotExist:
            logger.error(f'Payment not found for webhook: {payment_id}')
    
    return HttpResponse('OK', status=200)
```

---

## Environment Variables Required

Add to `.env` for production:

```bash
# Razorpay (India)
RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret
RAZORPAY_WEBHOOK_SECRET=your_webhook_secret

# OR Stripe (Global)
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...

# OR PayPal
PAYPAL_CLIENT_ID=your_paypal_client_id
PAYPAL_CLIENT_SECRET=your_paypal_client_secret
PAYPAL_MODE=live  # or 'sandbox' for testing
```

---

## Testing Checklist

Before going live:

- [ ] Replace simulated payment approval with real gateway integration
- [ ] Test payment flow end-to-end
- [ ] Verify webhook signature validation works
- [ ] Test payment failure scenarios
- [ ] Test duplicate payment prevention
- [ ] Verify order status updates correctly
- [ ] Test refund processing (if applicable)
- [ ] Set up payment monitoring and alerts
- [ ] Review payment logs for sensitive data leakage
- [ ] Test with real payment gateway sandbox/test mode
- [ ] Verify HTTPS is enforced on payment pages
- [ ] Test timeout scenarios

---

## Security Audit Points

1. ✅ No credit card data stored in database
2. ✅ Payment signatures verified
3. ✅ Webhook signatures verified
4. ✅ Atomic transactions for payment updates
5. ✅ Idempotency keys prevent duplicate charges
6. ✅ HTTPS enforced
7. ✅ Error messages don't leak sensitive info
8. ✅ Payment logs don't contain card details

---

## Support

For gateway-specific integration help:
- **Razorpay:** https://razorpay.com/support/
- **Stripe:** https://support.stripe.com/
- **PayPal:** https://developer.paypal.com/support/

---

**Last Updated:** January 31, 2026  
**Status:** ⚠️ **REQUIRES IMPLEMENTATION BEFORE PRODUCTION**
