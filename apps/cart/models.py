from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal
from apps.products.models import Product


class SiteSettings(models.Model):
    """Site-wide settings including shipping"""
    shipping_fee = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Standard shipping fee amount (set to 0 for free shipping)"
    )
    free_shipping_threshold = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('900.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Order amount above which shipping is free (in ₹)"
    )
    express_delivery_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('100.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Express delivery fee amount (set to 0 for free express delivery)"
    )
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'site_settings'
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'
    
    def __str__(self):
        return "Site Settings"
    
    def save(self, *args, **kwargs):
        # Ensure only one instance exists
        self.pk = 1
        super().save(*args, **kwargs)
    
    @classmethod
    def get_settings(cls):
        """Get the site settings instance, create if doesn't exist"""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj


class Cart(models.Model):
    """Shopping cart model"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Cart - {self.user.username}"
    
    @property
    def total_price(self):
        """Calculate total cart price"""
        return sum((item.subtotal for item in self.items.all()), Decimal('0.00'))
    
    @property
    def total_items(self):
        """Calculate total items in cart"""
        return sum(item.quantity for item in self.items.all())
    
    @property
    def shipping_fee(self):
        """Calculate shipping fee based on order total and settings"""
        site_settings = SiteSettings.get_settings()
        subtotal = self.total_price
        
        # If order total is less than free shipping threshold, apply shipping fee
        if subtotal < site_settings.free_shipping_threshold:
            # Order is below threshold, apply shipping fee if configured
            return site_settings.shipping_fee if site_settings.shipping_fee else Decimal('0.00')
        else:
            # Order is above threshold, shipping is free
            return Decimal('0.00')
    
    @property
    def grand_total(self):
        """Calculate grand total including shipping"""
        return self.total_price + self.shipping_fee
    
    class Meta:
        db_table = 'carts'


class CartItem(models.Model):
    """Cart item model"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    @property
    def subtotal(self):
        """Calculate subtotal for this item"""
        return self.product.get_price * self.quantity
    
    class Meta:
        db_table = 'cart_items'
        unique_together = ['cart', 'product']
