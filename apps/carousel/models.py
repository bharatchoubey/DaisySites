from django.db import models
from django.core.exceptions import ValidationError
from apps.products.validators import validate_image_file


def validate_safe_url(value):
    """Reject javascript: and data: URLs to prevent XSS"""
    stripped = value.strip().lower()
    if stripped.startswith('javascript:') or stripped.startswith('data:'):
        raise ValidationError('URLs starting with javascript: or data: are not allowed.')


class CarouselSlide(models.Model):
    """Carousel slide model for homepage slider"""
    title = models.CharField(max_length=200, help_text="Slide title/heading")
    subtitle = models.TextField(blank=True, help_text="Subtitle or description text (plain text only, no HTML)")
    image = models.ImageField(
        upload_to='carousel/',
        validators=[validate_image_file],
        help_text="Carousel background image (max 5MB, JPG/PNG/WEBP/GIF only)"
    )
    button_text = models.CharField(max_length=50, default="Learn More", help_text="Button text")
    button_url = models.CharField(max_length=200, validators=[validate_safe_url], help_text="Button link URL (e.g., /products/)")
    badge_text = models.CharField(max_length=50, blank=True, help_text="Optional badge text (e.g., LIMITED TIME)")
    badge_color = models.CharField(
        max_length=20,
        default='teal',
        help_text="Badge color class (teal, amber, blue, purple, green)"
    )
    overlay_opacity = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.7,
        help_text="Overlay opacity (0.0 to 1.0, higher = darker overlay for better text readability)"
    )
    is_active = models.BooleanField(default=True, help_text="Show this slide on the website")
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower = first, 0 = latest)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    class Meta:
        db_table = 'carousel_slides'
        ordering = ['display_order', '-created_at']
        verbose_name = 'Carousel Slide'
        verbose_name_plural = 'Carousel Slides'
