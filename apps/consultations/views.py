from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from datetime import datetime, timedelta, date
from .models import ConsultationType, TimeSlot, Consultation


def consultation_home(request):
    """Consultation landing page - check for upcoming appointments first"""
    upcoming_appointment = None
    
    # Check if user is authenticated and has upcoming appointments
    if request.user.is_authenticated:
        today = date.today()
        upcoming_appointment = Consultation.objects.filter(
            user=request.user,
            date__gte=today,
            status__in=['pending', 'confirmed']
        ).order_by('date', 'time').first()
    
    # If user has an upcoming appointment, show it
    if upcoming_appointment:
        context = {
            'upcoming_appointment': upcoming_appointment,
        }
        return render(request, 'consultations/consultation_home.html', context)
    
    # Otherwise, show the booking form directly
    return redirect('consultations:book_consultation')


@login_required
def book_consultation(request, type_id=None):
    """Book a doctor's appointment"""
    consultation_types = ConsultationType.objects.filter(is_active=True)
    selected_type = None
    
    if type_id:
        selected_type = get_object_or_404(ConsultationType, id=type_id, is_active=True)
    
    if request.method == 'POST':
        # Get form data
        patient_name = request.POST.get('patient_name')
        address = request.POST.get('address')
        phone_number = request.POST.get('phone_number')
        appointment_date_str = request.POST.get('appointment_date')
        appointment_time_str = request.POST.get('appointment_time')
        
        # Validate required fields
        if all([patient_name, address, phone_number, appointment_date_str, appointment_time_str]):
            try:
                appointment_date = datetime.strptime(appointment_date_str, '%Y-%m-%d').date()
                appointment_time = datetime.strptime(appointment_time_str, '%H:%M').time()
                
                # Check if the date is not in the past
                if appointment_date < date.today():
                    messages.error(request, 'Please select a future date for your appointment.')
                else:
                    # Get or create a default consultation type for doctor appointments
                    consultation_type, created = ConsultationType.objects.get_or_create(
                        name='Doctor Appointment',
                        defaults={
                            'description': 'General doctor consultation',
                            'duration_minutes': 30,
                            'price': 0,
                            'is_active': True
                        }
                    )
                    
                    # Create the appointment
                    consultation = Consultation.objects.create(
                        user=request.user,
                        consultation_type=consultation_type,
                        full_name=patient_name,
                        email=request.user.email,
                        phone=phone_number,
                        date=appointment_date,
                        time=appointment_time,
                        message=f"Address: {address}"
                    )
                    
                    messages.success(request, f'Appointment booked successfully! Your booking ID is {consultation.booking_id}')
                    return redirect('consultations:booking_confirmation', booking_id=consultation.booking_id)
                    
            except ValueError as e:
                messages.error(request, 'Invalid date or time format. Please try again.')
            except Exception as e:
                messages.error(request, 'There was an error booking your appointment. Please try again.')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    context = {
        'consultation_types': consultation_types,
        'selected_type': selected_type,
    }
    return render(request, 'consultations/book_consultation.html', context)


@login_required
def booking_confirmation(request, booking_id):
    """Show booking confirmation - only the booking owner can view"""
    consultation = get_object_or_404(Consultation, booking_id=booking_id, user=request.user)
    
    context = {
        'consultation': consultation,
    }
    return render(request, 'consultations/booking_confirmation.html', context)


@login_required
def my_consultations(request):
    """View user's consultations"""
    consultations = Consultation.objects.filter(user=request.user)
    
    context = {
        'consultations': consultations,
    }
    return render(request, 'consultations/my_consultations.html', context)


@login_required
@require_POST
def cancel_consultation(request, booking_id):
    """Cancel a consultation - POST only to prevent CSRF attacks"""
    consultation = get_object_or_404(Consultation, booking_id=booking_id, user=request.user)
    
    if consultation.status in ['pending', 'confirmed']:
        consultation.status = 'cancelled'
        consultation.save()
        messages.success(request, 'Your consultation has been cancelled.')
    else:
        messages.error(request, 'This consultation cannot be cancelled.')
    
    return redirect('consultations:my_consultations')
