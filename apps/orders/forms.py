from django import forms
import re

DELIVERY_CHOICES = [
    ('standard', 'Standard Delivery'),
    ('express', 'Express Delivery'),
]


class OrderForm(forms.Form):
    """Validated form for order creation"""
    full_name = forms.CharField(
        max_length=200,
        min_length=2,
        error_messages={
            'required': 'Full name is required.',
            'min_length': 'Name must be at least 2 characters.',
        }
    )
    email = forms.EmailField(
        error_messages={
            'required': 'Email is required.',
            'invalid': 'Please enter a valid email address.',
        }
    )
    phone = forms.CharField(
        max_length=15,
        min_length=10,
        error_messages={
            'required': 'Phone number is required.',
            'min_length': 'Phone number must be at least 10 digits.',
        }
    )
    address = forms.CharField(
        max_length=500,
        min_length=5,
        widget=forms.Textarea,
        error_messages={
            'required': 'Address is required.',
            'min_length': 'Please enter a complete address.',
        }
    )
    city = forms.CharField(
        max_length=100,
        min_length=2,
        error_messages={
            'required': 'City is required.',
        }
    )
    state = forms.CharField(
        max_length=100,
        min_length=2,
        error_messages={
            'required': 'State is required.',
        }
    )
    postal_code = forms.CharField(
        max_length=20,
        min_length=4,
        error_messages={
            'required': 'Postal code is required.',
            'min_length': 'Please enter a valid postal code.',
        }
    )
    country = forms.CharField(
        max_length=100,
        required=False,
    )
    delivery = forms.ChoiceField(
        choices=DELIVERY_CHOICES,
        error_messages={
            'invalid_choice': 'Invalid delivery option.',
        }
    )
    notes = forms.CharField(
        max_length=1000,
        required=False,
        widget=forms.Textarea,
    )

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')
        # Remove spaces, dashes, and parentheses for validation
        digits = re.sub(r'[\s\-\(\)\+]', '', phone)
        if not digits.isdigit():
            raise forms.ValidationError('Phone number must contain only digits.')
        if len(digits) < 10:
            raise forms.ValidationError('Phone number must be at least 10 digits.')
        return phone

    def clean_postal_code(self):
        postal_code = self.cleaned_data.get('postal_code', '')
        # Allow alphanumeric postal codes (e.g., Indian: 110001, UK: SW1A 1AA)
        cleaned = re.sub(r'[\s\-]', '', postal_code)
        if not cleaned.isalnum():
            raise forms.ValidationError('Postal code must contain only letters and numbers.')
        return postal_code

    def clean_country(self):
        country = self.cleaned_data.get('country', '').strip()
        if not country:
            return 'India'
        return country
