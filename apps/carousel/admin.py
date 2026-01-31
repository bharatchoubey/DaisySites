from django.contrib import admin
from .models import CarouselSlide


@admin.register(CarouselSlide)
class CarouselSlideAdmin(admin.ModelAdmin):
    list_display = ['title', 'button_text', 'is_active', 'display_order', 'created_at']
    list_filter = ['is_active', 'created_at', 'badge_color']
    search_fields = ['title', 'subtitle', 'button_text']
    list_editable = ['is_active', 'display_order']
    ordering = ['display_order', '-created_at']
    
    fieldsets = (
        ('Content', {
            'fields': ('title', 'subtitle', 'image')
        }),
        ('Button', {
            'fields': ('button_text', 'button_url')
        }),
        ('Badge', {
            'fields': ('badge_text', 'badge_color'),
            'classes': ('collapse',)
        }),
        ('Display Settings', {
            'fields': ('is_active', 'display_order', 'overlay_opacity')
        }),
    )
