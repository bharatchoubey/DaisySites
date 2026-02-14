from django.contrib import admin
from django.utils.html import format_html
from .models import Cart, CartItem, SiteSettings, SiteLogo


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'updated_at']
    inlines = [CartItemInline]


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'product', 'quantity', 'created_at']
    list_filter = ['created_at']


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ['shipping_fee', 'free_shipping_threshold', 'express_delivery_fee', 'updated_at']
    
    def has_add_permission(self, request):
        # Only allow one instance
        return not SiteSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Prevent deletion
        return False


@admin.register(SiteLogo)
class SiteLogoAdmin(admin.ModelAdmin):
    list_display = ['name', 'logo_preview', 'is_active', 'uploaded_at']
    list_editable = ['is_active']
    list_filter = ['is_active']
    readonly_fields = ['logo_preview_large', 'uploaded_at']

    def logo_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:32px; border-radius:4px; background:#1a1a2e; padding:4px;" />',
                obj.image.url,
            )
        return '-'
    logo_preview.short_description = 'Preview'

    def logo_preview_large(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height:80px; border-radius:6px; background:#1a1a2e; padding:8px;" />',
                obj.image.url,
            )
        return '-'
    logo_preview_large.short_description = 'Current Logo'

    def save_model(self, request, obj, form, change):
        """Model.save() already deactivates others when is_active=True."""
        super().save_model(request, obj, form, change)
