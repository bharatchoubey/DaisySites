# Cache Corruption Recovery Guide

This guide helps you detect, prevent, and recover from cache corruption in DaisySites.

---

## 🛡️ Protection Mechanisms (Already Implemented)

### 1. **Smart Cache Middleware** ✅
- **ETag Validation**: Generates content hash to detect corrupted cache
- **Vary Headers**: Ensures correct cache per user state
- **Stale-if-error**: Falls back to stale cache if server error occurs
- **Error Handling**: Gracefully handles header generation failures
- **Location**: `config/middleware.py` → `SmartCacheMiddleware`

### 2. **Safe Cache Operations** ✅
- **Wrapper Functions**: All cache operations wrapped with error handling
- **Graceful Degradation**: App continues working if cache fails
- **Automatic Logging**: All cache errors logged for monitoring
- **Location**: `apps/cart/cache_utils.py`

### 3. **WhiteNoise Manifest Protection** ✅
- **Non-Strict Mode**: `WHITENOISE_MANIFEST_STRICT = False`
- **Fallback**: Serves non-hashed files if manifest is corrupted
- **Auto-Recovery**: Regenerates manifest on next `collectstatic`
- **Location**: `config/settings.py` (line 167)

### 4. **Custom Error Handlers** ✅
- **500 Error Detection**: Automatically detects cache corruption on server errors
- **Auto-Clear**: Attempts to clear corrupted cache automatically
- **User Guidance**: Shows recovery steps if auto-clear fails
- **Location**: `apps/cart/error_handlers.py`

---

## 🔍 Detecting Cache Corruption

### Symptoms:
- ❌ 500 Internal Server Error
- ❌ Stale content showing after updates
- ❌ Inconsistent page rendering
- ❌ "Vary header missing" warnings
- ❌ WhiteNoise manifest errors
- ❌ Rate limiting not working correctly

### Diagnostic Commands:

#### Check Cache Health
```bash
# Basic health check
python manage.py check_cache

# Test all cache operations (GET/SET/DELETE)
python manage.py check_cache --test

# Output:
# === DaisySites Cache Health Check ===
# Checking cache: default
#   Backend: LocMemCache
#   Status: ✓ Healthy
```

#### Check Django System
```bash
# Run Django's built-in checks
python manage.py check

# Check deployment configuration
python manage.py check --deploy
```

#### Check Logs
```bash
# View recent cache errors
tail -n 100 logs/django.log | grep -i "cache"

# Or if using Gunicorn error log
tail -n 100 gunicorn_error.log | grep -i "cache"
```

---

## 🔧 Recovery Procedures

### Method 1: Management Command (Recommended)

```bash
# 1. Check cache status
python manage.py check_cache

# 2. If unhealthy, clear cache
python manage.py check_cache --clear

# 3. Restart server
pkill -f gunicorn
gunicorn config.wsgi:application -c gunicorn.conf.py --workers 1

# 4. Verify health
python manage.py check_cache --test
```

### Method 2: Django Shell (Manual)

```python
# Open Django shell
python manage.py shell

# Import cache
from django.core.cache import cache
from apps.cart.cache_utils import is_cache_healthy, clear_cache_safely

# Check health
healthy, message = is_cache_healthy()
print(f"Healthy: {healthy}, Message: {message}")

# Clear cache safely
result = clear_cache_safely()
print(f"Cache cleared: {result}")

# Or use direct cache clear
cache.clear()
```

### Method 3: Python Code (Direct)

```python
from django.core.cache import cache

# Clear all cache
cache.clear()

# Or clear specific keys
cache.delete('login_rate_127.0.0.1')
cache.delete('register_rate_127.0.0.1')

# Verify
print(cache.get('test_key'))  # Should print: None
```

### Method 4: WhiteNoise Manifest Recovery

```bash
# If static files aren't loading or showing wrong versions:

# 1. Remove corrupted manifest
rm -f staticfiles/staticfiles.json

# 2. Regenerate static files
python manage.py collectstatic --noinput --clear

# 3. Restart server
pkill -f gunicorn
gunicorn config.wsgi:application -c gunicorn.conf.py --workers 1
```

### Method 5: Nuclear Option (Complete Reset)

```bash
# Clear everything and rebuild from scratch

# 1. Stop server
pkill -f gunicorn

# 2. Clear Python cache
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -name "*.pyc" -delete 2>/dev/null

# 3. Clear Django cache (if using Redis)
redis-cli FLUSHDB  # Only if using Redis

# 4. Clear static files
rm -rf staticfiles/
python manage.py collectstatic --noinput

# 5. Clear browser cache
# Ctrl+Shift+Delete → Clear all cached images and files

# 6. Restart server
gunicorn config.wsgi:application -c gunicorn.conf.py --workers 1
```

---

## 🚨 Automatic Recovery (Built-in)

### When 500 Error Occurs:

The custom error handler automatically:
1. ✅ Checks cache health
2. ✅ Detects corruption
3. ✅ Attempts to clear cache
4. ✅ Logs the incident
5. ✅ Shows recovery steps to user

**User sees:**
```
⚠️ Cache Issue Detected
Cache corruption detected: GET returned None instead of expected value

✓ Cache has been automatically cleared. Please try refreshing the page.
```

### Graceful Degradation:

If cache is unavailable, the app still works:
- ✅ Rate limiting skipped (allows access rather than blocking)
- ✅ Pages load without cache headers
- ✅ No 500 errors due to cache failures
- ✅ Errors logged for admin review

---

## 🔄 Prevention Best Practices

### 1. Regular Health Checks

Add to cron (production):
```bash
# Check cache health every hour
0 * * * * cd /path/to/DaisySites && /path/to/venv/bin/python manage.py check_cache >> /var/log/cache_health.log 2>&1
```

### 2. Monitoring Alerts

Set up alerts for cache errors:
```python
# In settings.py LOGGING configuration
LOGGING = {
    'handlers': {
        'cache_error': {
            'level': 'ERROR',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'logs/cache_errors.log',
            'filters': ['cache_filter'],
        }
    }
}
```

### 3. Cache Backend Recommendations

**Development:**
```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        # Simple, no corruption risk, resets on restart
    }
}
```

**Production (Small Scale):**
```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
        'LOCATION': '/var/tmp/django_cache',
        # Persistent, survives restarts
    }
}
```

**Production (High Scale):**
```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'socket_connect_timeout': 5,
            'socket_timeout': 5,
            'retry_on_timeout': True,  # Auto-retry on timeout
        }
    }
}
```

### 4. Regular Maintenance

```bash
# Weekly: Clear cache and rebuild
python manage.py check_cache --clear
python manage.py collectstatic --noinput --clear

# Monthly: Check for corrupted files
python manage.py check_cache --test
```

---

## 📊 Cache Corruption Scenarios & Solutions

### Scenario 1: Redis Connection Lost

**Symptoms:**
- Rate limiting stops working
- Login rate limits not enforced

**Cause:**
- Redis server down
- Network issues
- Connection timeout

**Recovery:**
```bash
# Check Redis
redis-cli ping
# Should return: PONG

# If not responding, restart Redis
sudo systemctl restart redis

# Or use Docker
docker restart redis-container

# Test connection
python manage.py check_cache --test
```

**Prevention:**
- Use `retry_on_timeout` in Redis settings
- Monitor Redis health
- Set connection timeouts

---

### Scenario 2: WhiteNoise Manifest Corrupted

**Symptoms:**
- CSS/JS files return 404
- Missing or wrong static files
- "ValueError: Missing staticfiles manifest entry"

**Cause:**
- Interrupted `collectstatic`
- File system error
- Concurrent writes to manifest

**Recovery:**
```bash
# 1. Remove corrupted manifest
rm -f staticfiles/staticfiles.json

# 2. Regenerate
python manage.py collectstatic --noinput --clear

# 3. Restart server
pkill -f gunicorn && gunicorn config.wsgi:application

# 4. Hard refresh browser
# Ctrl+Shift+R
```

**Prevention:**
- Set `WHITENOISE_MANIFEST_STRICT = False` ✅ (already set)
- Don't interrupt `collectstatic`
- Run `collectstatic` in deployment pipeline

---

### Scenario 3: Browser Cache Corrupted

**Symptoms:**
- Page loads partially
- CSS/JS not applied
- Mixed old/new content

**Cause:**
- Network interruption during download
- Browser crash during cache write
- Disk full

**Recovery (User-side):**
```bash
# Method 1: Hard Refresh
Ctrl + Shift + R (Windows/Linux)
Cmd + Shift + R (Mac)

# Method 2: Clear Browser Cache
Chrome: Settings → Privacy → Clear browsing data
Firefox: Settings → Privacy → Clear Data
Edge: Settings → Privacy → Choose what to clear

# Method 3: Empty Cache and Hard Reload
1. Open DevTools (F12)
2. Right-click refresh button
3. Select "Empty Cache and Hard Reload"
```

**Prevention:**
- Use `must-revalidate` in Cache-Control ✅ (already set)
- Add ETags for content validation ✅ (already set)
- Set reasonable cache duration (48h) ✅ (already set)

---

### Scenario 4: LocMemCache Reset on Restart

**Symptoms:**
- Rate limits reset after server restart
- All cached data lost

**Cause:**
- LocMemCache stores in RAM
- Server restart clears memory

**Recovery:**
```bash
# This is expected behavior for LocMemCache
# No recovery needed - cache rebuilds automatically
```

**Prevention:**
- Use Redis or FileBasedCache for persistence
- Document that LocMemCache is ephemeral
- Configure Redis for production:

```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

---

### Scenario 5: CDN Cache Corruption

**Symptoms:**
- Some users see old version
- Inconsistent content across regions

**Cause:**
- CDN cached corrupted response
- CDN didn't invalidate after update

**Recovery:**
```bash
# Cloudflare
curl -X POST "https://api.cloudflare.com/client/v4/zones/{zone_id}/purge_cache" \
  -H "Authorization: Bearer {api_token}" \
  -H "Content-Type: application/json" \
  --data '{"purge_everything":true}'

# AWS CloudFront
aws cloudfront create-invalidation \
  --distribution-id {distribution_id} \
  --paths "/*"

# Or use CDN dashboard to purge all cache
```

**Prevention:**
- Set appropriate cache TTLs
- Use cache invalidation after deployments
- Monitor CDN cache hit rates

---

## 🔍 Cache Validation Headers Explained

### Current Implementation:

```python
# Cache-Control header
response['Cache-Control'] = 'public, must-revalidate, max-age=172800, stale-if-error=86400'
```

**What each directive does:**

**`public`**  
✅ Allows caching by browsers and proxies  
✅ Content is not user-specific

**`must-revalidate`**  
✅ CRITICAL FOR CORRUPTION PREVENTION  
✅ Forces browser to check with server when cache expires  
✅ Browser can't use expired cache without validation  
✅ Ensures users don't see corrupted stale data

**`max-age=172800`**  
✅ Cache valid for 48 hours  
✅ Browser won't check server during this time  
✅ After 48h, must revalidate with server

**`stale-if-error=86400`**  
✅ NEW: If server returns error (500), use stale cache for 24 hours  
✅ Prevents showing error page due to temporary server issues  
✅ Graceful degradation during outages

### ETag Header:

```python
# Generated for each response
response['ETag'] = '"abc123def456"'  # MD5 hash of content
```

**How it prevents corruption:**
1. Server sends ETag with response
2. Browser caches content + ETag
3. On revalidation, browser sends: `If-None-Match: "abc123def456"`
4. Server compares ETag:
   - Match → 304 Not Modified (use cache)
   - Mismatch → 200 OK (download fresh content)
5. Corrupted cache has wrong ETag → fresh download

### Vary Header:

```python
response['Vary'] = 'Cookie'
```

**Why it's important:**
- Different users get different content (logged in vs anonymous)
- `Vary: Cookie` tells cache to store separate versions per cookie state
- Prevents user A from seeing user B's cached content
- Prevents corruption from serving wrong cached version

---

## 🧪 Testing Cache Corruption Handling

### Test 1: Simulate Cache Failure

```python
# In Django shell
python manage.py shell

from django.core.cache import cache
from apps.cart.cache_utils import safe_cache_get, safe_cache_set

# Set corrupted value
cache._cache = None  # Simulate backend failure

# Test safe operations
result = safe_cache_get('test_key')
print(result)  # Should return None (default) without crashing

# Check logs
# Should see: "Cache GET error for key 'test_key': ..."
```

### Test 2: Simulate WhiteNoise Manifest Corruption

```bash
# 1. Corrupt the manifest
echo "invalid json" > staticfiles/staticfiles.json

# 2. Start server
gunicorn config.wsgi:application

# 3. Load site
curl http://localhost:8000/

# Expected: Site loads with fallback (no crash)
# WHITENOISE_MANIFEST_STRICT = False prevents crash

# 4. Fix by regenerating
python manage.py collectstatic --noinput --clear
```

### Test 3: Simulate Browser Cache Corruption

```bash
# 1. Load page with DevTools open
# 2. Go to Application tab → Cache Storage
# 3. Delete or modify cached entry
# 4. Reload page

# Expected: Server sends fresh content (ETag mismatch)
# Status: 200 OK (not 304)
```

---

## 📝 Cache Recovery Cheat Sheet

| Issue | Quick Fix | Command |
|-------|-----------|---------|
| Cache not working | Check health | `python manage.py check_cache` |
| Cache corrupted | Clear cache | `python manage.py check_cache --clear` |
| Static files 404 | Rebuild manifest | `python manage.py collectstatic --clear` |
| Rate limiting broken | Clear rate keys | See "Clear Specific Keys" below |
| Server error 500 | Auto-clears | Handled automatically |
| Stale content | Hard refresh | `Ctrl+Shift+R` |

### Clear Specific Cache Keys:

```python
python manage.py shell

from django.core.cache import cache

# Clear all rate limiting keys
cache.delete_pattern('login_rate_*')
cache.delete_pattern('register_rate_*')

# Clear specific user session
cache.delete('login_rate_127.0.0.1')
```

---

## 🔒 Production Recommendations

### 1. Use Redis (Highly Recommended)

**Why:**
- Persistent (survives restarts)
- Supports clustering (high availability)
- Built-in corruption detection
- Automatic failover
- Better performance

**Setup:**
```bash
# Install Redis
sudo apt-get install redis-server  # Ubuntu
brew install redis                 # Mac

# Install Python client
pip install redis django-redis

# Configure
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'SOCKET_CONNECT_TIMEOUT': 5,
            'SOCKET_TIMEOUT': 5,
            'RETRY_ON_TIMEOUT': True,
            'CONNECTION_POOL_KWARGS': {
                'max_connections': 50,
                'retry_on_timeout': True,
            }
        }
    }
}
```

### 2. Monitor Cache Health

**Sentry Integration:**
```python
# Install
pip install sentry-sdk

# Configure (settings.py)
import sentry_sdk
sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0,
    # Enable cache monitoring
    integrations=[sentry_sdk.integrations.django.DjangoIntegration()],
)
```

**CloudWatch (AWS):**
```bash
# Log cache errors to CloudWatch
# Configure in settings.py LOGGING
```

### 3. Automated Cache Clearing

**Add to deployment pipeline:**
```bash
#!/bin/bash
# deploy.sh

echo "Deploying DaisySites..."

# Clear cache before deployment
python manage.py check_cache --clear

# Collect static files
python manage.py collectstatic --noinput --clear

# Run migrations
python manage.py migrate --noinput

# Restart server
sudo systemctl restart gunicorn

# Health check
python manage.py check_cache --test

echo "Deployment complete!"
```

---

## 🎯 Cache Configuration Reference

### Current Settings (config/settings.py)

```python
# HTML caching: 48 hours with corruption protection
MIDDLEWARE = [
    'config.middleware.SmartCacheMiddleware',  # Handles cache corruption
]

# Static file caching: 48 hours
WHITENOISE_MAX_AGE = 172800  # 48 hours

# WhiteNoise corruption handling
WHITENOISE_MANIFEST_STRICT = False  # Don't crash on manifest corruption

# Cache backend (change to Redis for production)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}
```

### Recommended Production Settings:

```python
# Use Redis for production
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'RETRY_ON_TIMEOUT': True,
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}

# Enable Redis cache health checks
DJANGO_REDIS_IGNORE_EXCEPTIONS = False  # Raise errors (don't silently fail)
```

---

## 📞 Support & Troubleshooting

### Still Having Issues?

1. **Check the logs:**
   ```bash
   tail -f logs/django.log
   tail -f gunicorn_error.log
   ```

2. **Run full diagnostic:**
   ```bash
   python manage.py check_cache --test
   python manage.py check --deploy
   ```

3. **Check Redis (if using):**
   ```bash
   redis-cli ping
   redis-cli info memory
   redis-cli dbsize
   ```

4. **Verify file permissions:**
   ```bash
   ls -la staticfiles/
   ls -la media/
   ```

5. **Check disk space:**
   ```bash
   df -h
   ```

---

## ✅ Summary

DaisySites now has **comprehensive cache corruption protection**:

✅ **Detection** — Automatic health checks on every error  
✅ **Recovery** — Auto-clear corrupted cache  
✅ **Prevention** — ETag validation, safe cache operations  
✅ **Degradation** — App works even if cache fails  
✅ **Monitoring** — All cache errors logged  
✅ **Tools** — Management command for diagnostics  
✅ **Documentation** — Complete recovery procedures  

**The site will never crash due to cache issues** — it automatically detects, clears, and recovers from cache corruption while keeping the service online.
