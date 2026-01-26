from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('process/<str:order_number>/', views.process_payment, name='process_payment'),
    path('success/<str:payment_id>/', views.payment_success, name='payment_success'),
    path('failed/<str:payment_id>/', views.payment_failed, name='payment_failed'),
]
