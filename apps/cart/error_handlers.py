"""
Custom error handlers for DaisySites.
Handles cache corruption and other errors gracefully.
"""

import logging
from django.shortcuts import render
from django.http import JsonResponse
from .cache_utils import is_cache_healthy, clear_cache_safely

logger = logging.getLogger(__name__)


def handler500(request):
    """
    Custom 500 error handler with cache corruption detection.
    If cache corruption is detected, attempts to clear cache and suggests recovery.
    """
    # Check if cache might be the issue
    cache_healthy, cache_message = is_cache_healthy()
    
    context = {
        'error_type': 'Server Error',
        'error_code': 500,
        'cache_issue': not cache_healthy,
        'cache_message': cache_message if not cache_healthy else None,
    }
    
    # Log the error with cache status
    logger.error(f'500 Error - Cache Status: {cache_message}')
    
    # If cache is corrupted, attempt to clear it
    if not cache_healthy:
        logger.warning('Cache corruption detected during 500 error. Attempting to clear cache.')
        if clear_cache_safely():
            logger.info('Cache cleared successfully after corruption detection.')
            context['cache_cleared'] = True
        else:
            logger.error('Failed to clear corrupted cache.')
            context['cache_cleared'] = False
    
    # Return error page
    return render(request, 'errors/500.html', context, status=500)


def handler404(request, exception):
    """Custom 404 error handler."""
    return render(request, 'errors/404.html', {
        'error_type': 'Page Not Found',
        'error_code': 404,
    }, status=404)


def handler403(request, exception):
    """Custom 403 error handler."""
    return render(request, 'errors/403.html', {
        'error_type': 'Forbidden',
        'error_code': 403,
    }, status=403)


def api_exception_handler(exc, context):
    """
    Custom exception handler for API views.
    Handles cache errors gracefully in API responses.
    """
    from rest_framework.views import exception_handler
    
    # Get standard error response
    response = exception_handler(exc, context)
    
    # If cache corruption detected, add cache status to response
    if response is not None:
        cache_healthy, cache_message = is_cache_healthy()
        if not cache_healthy:
            logger.error(f'API error with cache corruption: {cache_message}')
            if response.data and isinstance(response.data, dict):
                response.data['cache_error'] = True
                response.data['cache_message'] = 'Cache service unavailable'
    
    return response
