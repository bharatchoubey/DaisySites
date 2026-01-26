from django.db import models
from django.conf import settings
import uuid


class ConsultationType(models.Model):
    """Types of consultations offered"""
    name = models.CharField(max_length=100)
    description = models.TextField()
    duration_minutes = models.PositiveIntegerField(default=30)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f'{self.name} ({self.duration_minutes} min)'


class TimeSlot(models.Model):
    """Available time slots for consultations"""
    DAYS_OF_WEEK = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['day_of_week', 'start_time']
        unique_together = ['day_of_week', 'start_time']
    
    def __str__(self):
        return f'{self.get_day_of_week_display()} {self.start_time.strftime("%H:%M")} - {self.end_time.strftime("%H:%M")}'


class Consultation(models.Model):
    """Booked consultations"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    booking_id = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='consultations',
        null=True,
        blank=True
    )
    consultation_type = models.ForeignKey(
        ConsultationType,
        on_delete=models.PROTECT,
        related_name='bookings'
    )
    
    # Contact info (for non-registered users)
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    
    # Booking details
    date = models.DateField()
    time = models.TimeField()
    message = models.TextField(blank=True, help_text='Additional notes or questions')
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', '-time']
    
    def __str__(self):
        return f'{self.full_name} - {self.consultation_type.name} on {self.date}'
    
    def save(self, *args, **kwargs):
        if not self.booking_id:
            self.booking_id = f'CON-{uuid.uuid4().hex[:8].upper()}'
        super().save(*args, **kwargs)
