from django.urls import path
from . import views

app_name = 'consultations'

urlpatterns = [
    path('', views.consultation_home, name='consultation_home'),
    path('book/', views.book_consultation, name='book_consultation'),
    path('book/<int:type_id>/', views.book_consultation, name='book_consultation_type'),
    path('confirmation/<str:booking_id>/', views.booking_confirmation, name='booking_confirmation'),
    path('my-consultations/', views.my_consultations, name='my_consultations'),
    path('cancel/<str:booking_id>/', views.cancel_consultation, name='cancel_consultation'),
]
