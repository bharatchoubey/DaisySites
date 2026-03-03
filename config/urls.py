"""
URL configuration for DaisySites project.
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # App URLs
    path('', include('apps.products.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('cart/', include('apps.cart.urls')),
    path('orders/', include('apps.orders.urls')),
    path('payments/', include('apps.payments.urls')),
    path('blog/', include('apps.blog.urls')),
    path('consultations/', include('apps.consultations.urls')),
    
    # API URLs
    path('api/', include('apps.api.urls')),
    
    # Serve media files (works in both DEBUG=True and DEBUG=False)
    # In production, use Nginx or cloud storage (S3) for better performance
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]

# Custom error handlers (with cache corruption handling)
handler404 = 'apps.cart.error_handlers.handler404'
handler403 = 'apps.cart.error_handlers.handler403'
handler500 = 'apps.cart.error_handlers.handler500'
