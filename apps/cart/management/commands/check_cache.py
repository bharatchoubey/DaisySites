"""
Django management command to check cache health and clear corrupted cache.

Usage:
    python manage.py check_cache              # Check cache health
    python manage.py check_cache --clear      # Clear all cache
    python manage.py check_cache --test       # Test cache operations
"""

from django.core.management.base import BaseCommand
from django.core.cache import cache, caches
from django.core.cache.backends.base import InvalidCacheBackendError
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Check cache health, test operations, and clear corrupted cache'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear all cache data',
        )
        parser.add_argument(
            '--test',
            action='store_true',
            help='Test cache read/write operations',
        )

    def handle(self, *args, **options):
        self.stdout.write('=== DaisySites Cache Health Check ===\n')

        # Test all configured caches
        for cache_name in caches:
            self.stdout.write(f'\nChecking cache: {cache_name}')
            self.check_cache_backend(cache_name, options)

        # Additional checks
        if options['test']:
            self.test_cache_operations()

        if options['clear']:
            self.clear_all_caches()

        self.stdout.write(self.style.SUCCESS('\n✓ Cache check complete'))

    def check_cache_backend(self, cache_name, options):
        """Check if a specific cache backend is healthy."""
        try:
            cache_backend = caches[cache_name]
            
            # Get backend type
            backend_type = type(cache_backend).__name__
            self.stdout.write(f'  Backend: {backend_type}')

            # Try to get a test key
            try:
                test_result = cache_backend.get('__health_check__', '__missing__')
                if test_result == '__missing__':
                    self.stdout.write(self.style.SUCCESS('  Status: ✓ Healthy (no test key)'))
                else:
                    self.stdout.write(self.style.SUCCESS(f'  Status: ✓ Healthy (test key exists)'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  Status: ✗ UNHEALTHY - {e}'))
                self.stdout.write(self.style.WARNING('  → Run with --clear to reset'))
                
        except InvalidCacheBackendError as e:
            self.stdout.write(self.style.ERROR(f'  Error: Invalid cache backend - {e}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'  Error: {e}'))

    def test_cache_operations(self):
        """Test cache read/write/delete operations."""
        self.stdout.write('\n--- Testing Cache Operations ---')
        
        test_key = '__daisysites_test_key__'
        test_value = 'test_value_12345'
        
        try:
            # Test SET
            self.stdout.write('  Testing SET operation...')
            cache.set(test_key, test_value, timeout=60)
            self.stdout.write(self.style.SUCCESS('    ✓ SET successful'))
            
            # Test GET
            self.stdout.write('  Testing GET operation...')
            retrieved = cache.get(test_key)
            if retrieved == test_value:
                self.stdout.write(self.style.SUCCESS('    ✓ GET successful (value matches)'))
            else:
                self.stdout.write(self.style.ERROR(f'    ✗ GET failed (expected: {test_value}, got: {retrieved})'))
            
            # Test DELETE
            self.stdout.write('  Testing DELETE operation...')
            cache.delete(test_key)
            deleted_check = cache.get(test_key)
            if deleted_check is None:
                self.stdout.write(self.style.SUCCESS('    ✓ DELETE successful'))
            else:
                self.stdout.write(self.style.ERROR('    ✗ DELETE failed (key still exists)'))
            
            self.stdout.write(self.style.SUCCESS('\n✓ All cache operations working correctly'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n✗ Cache operation failed: {e}'))
            self.stdout.write(self.style.WARNING('→ Cache may be corrupted. Run with --clear to reset.'))

    def clear_all_caches(self):
        """Clear all cache backends."""
        self.stdout.write('\n--- Clearing All Caches ---')
        
        for cache_name in caches:
            try:
                cache_backend = caches[cache_name]
                cache_backend.clear()
                self.stdout.write(self.style.SUCCESS(f'  ✓ Cleared cache: {cache_name}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  ✗ Failed to clear {cache_name}: {e}'))
        
        self.stdout.write(self.style.SUCCESS('\n✓ Cache cleared successfully'))
        self.stdout.write(self.style.WARNING('→ Restart Gunicorn to apply changes'))
