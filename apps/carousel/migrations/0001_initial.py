# Generated migration for CarouselSlide model

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='CarouselSlide',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(help_text='Slide title/heading', max_length=200)),
                ('subtitle', models.TextField(blank=True, help_text='Subtitle or description text')),
                ('image', models.ImageField(help_text='Carousel background image', upload_to='carousel/')),
                ('button_text', models.CharField(default='Learn More', help_text='Button text', max_length=50)),
                ('button_url', models.CharField(help_text='Button link URL (e.g., /products/)', max_length=200)),
                ('badge_text', models.CharField(blank=True, help_text='Optional badge text (e.g., LIMITED TIME)', max_length=50)),
                ('badge_color', models.CharField(default='teal', help_text='Badge color class (teal, amber, blue, purple, green)', max_length=20)),
                ('overlay_opacity', models.DecimalField(decimal_places=2, default=0.6, help_text='Overlay opacity (0.0 to 1.0)', max_digits=3)),
                ('is_active', models.BooleanField(default=True, help_text='Show this slide on the website')),
                ('display_order', models.PositiveIntegerField(default=0, help_text='Display order (lower = first, 0 = latest)')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Carousel Slide',
                'verbose_name_plural': 'Carousel Slides',
                'db_table': 'carousel_slides',
                'ordering': ['display_order', '-created_at'],
            },
        ),
    ]
