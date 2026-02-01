# Generated migration for SiteSettings model

from django.db import migrations, models
import django.core.validators
from decimal import Decimal


class Migration(migrations.Migration):

    dependencies = [
        ('cart', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='SiteSettings',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('shipping_fee', models.DecimalField(decimal_places=2, default=Decimal('0.00'), help_text='Shipping fee amount (set to 0 for free shipping)', max_digits=10, validators=[django.core.validators.MinValueValidator(Decimal('0.00'))])),
                ('free_shipping_threshold', models.DecimalField(decimal_places=2, default=Decimal('900.00'), help_text='Order amount above which shipping is free (in ₹)', max_digits=10, validators=[django.core.validators.MinValueValidator(Decimal('0.00'))])),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'db_table': 'site_settings',
                'verbose_name': 'Site Settings',
                'verbose_name_plural': 'Site Settings',
            },
        ),
    ]
