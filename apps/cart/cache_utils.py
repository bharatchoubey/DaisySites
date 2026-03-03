"""
Cache utility functions for DaisySites.
Handles cache corruption detection and recovery.
"""

import logging
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)


def is_cache_healthy():
    """
    Check if cache is healthy by testing basic operations.
    Returns: (is_healthy: bool, error_message: str)
    """
    test_key = '__cache_health_check__'
    test_value = 'health_check_value'
    
    try:
        # Test SET
        cache.set(test_key, test_value, timeout=10)
        
        # Test GET
        retrieved = cache.get(test_key)
        if retrieved != test_value:
            return False, f'Cache corruption detected: GET returned {retrieved} instead of {test_value}'
        
        # Test DELETE
        cache.delete(test_key)
        deleted_check = cache.get(test_key)
        if deleted_check is not None:
            return False, 'Cache corruption detected: DELETE operation failed'
        
        return True, 'Cache is healthy'
    
    except Exception as e:
        return False, f'Cache error: {str(e)}'


def safe_cache_get(key, default=None):
    """
    Safely get value from cache with corruption handling.
    Returns default value if cache is corrupted or key doesn't exist.
    """
    try:
        return cache.get(key, default)
    except Exception as e:
        logger.error(f'Cache GET error for key "{key}": {e}')
        return default


def safe_cache_set(key, value, timeout=None):
    """
    Safely set value in cache with error handling.
    Returns True if successful, False if failed.
    """
    try:
        cache.set(key, value, timeout=timeout)
        return True
    except Exception as e:
        logger.error(f'Cache SET error for key "{key}": {e}')
        return False


def safe_cache_delete(key):
    """
    Safely delete key from cache with error handling.
    Returns True if successful, False if failed.
    """
    try:
        cache.delete(key)
        return True
    except Exception as e:
        logger.error(f'Cache DELETE error for key "{key}": {e}')
        return False


def clear_cache_safely():
    """
    Safely clear entire cache with error handling.
    Returns True if successful, False if failed.
    """
    try:
        cache.clear()
        logger.info('Cache cleared successfully')
        return True
    except Exception as e:
        logger.error(f'Cache CLEAR error: {e}')
        return False


def get_cache_stats():
    """
    Get cache statistics and health information.
    Returns dict with cache status.
    """
    stats = {
        'backend': type(cache).__name__,
        'healthy': False,
        'error': None,
    }
    
    # Check health
    is_healthy, message = is_cache_healthy()
    stats['healthy'] = is_healthy
    stats['message'] = message
    
    if not is_healthy:
        stats['error'] = message
    
    # Try to get cache info (if backend supports it)
    try:
        if hasattr(cache, '_cache'):
            backend = cache._cache
            if hasattr(backend, 'info'):
                stats['info'] = backend.info()
    except Exception:
        pass
    
    return stats
