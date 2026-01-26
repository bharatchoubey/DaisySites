from django.contrib import admin
from .models import ConsultationType, TimeSlot, Consultation


@admin.register(ConsultationType)
class ConsultationTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'duration_minutes', 'price', 'is_active']
    list_filter = ['is_active']


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ['day_of_week', 'start_time', 'end_time', 'is_active']
    list_filter = ['day_of_week', 'is_active']


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ['booking_id', 'full_name', 'consultation_type', 'date', 'time', 'status']
    list_filter = ['status', 'consultation_type', 'date']
    search_fields = ['booking_id', 'full_name', 'email', 'phone']
    date_hierarchy = 'date'
    readonly_fields = ['booking_id', 'created_at', 'updated_at']
