# Generated migration for express_delivery_fee field

from django.db import migrations, models
import django.core.validators
from decimal import Decimal


class Migration(migrations.Migration):

    dependencies = [
        ('cart', '0002_sitesettings'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitesettings',
            name='express_delivery_fee',
            field=models.DecimalField(decimal_places=2, default=Decimal('100.00'), help_text='Express delivery fee amount (set to 0 for free express delivery)', max_digits=10, validators=[django.core.validators.MinValueValidator(Decimal('0.00'))]),
        ),
    ]
