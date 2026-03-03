# Cache Control Guide for DaisySites

This guide explains how to control caching behavior during development and production.

---

## 🚀 Quick Fix: See Changes Immediately (Development)

### Method 1: Browser Hard Refresh ⚡ **FASTEST**
```
Windows/Linux: Ctrl + Shift + R  or  Ctrl + F5
Mac: Cmd + Shift + R
```
This forces the browser to reload everything without using cache.

### Method 2: Disable Cache in DevTools 🔧 **BEST FOR DEVELOPMENT**
1. Open Browser DevTools (`F12`)
2. Click the **Network** tab
3. Check **"Disable cache"** checkbox
4. Keep DevTools open while working

This completely disables caching as long as DevTools is open.

### Method 3: Server-Side (Django) ✅ **AUTOMATIC**

**Already configured!** The `NoCacheMiddleware` automatically disables browser caching when `DEBUG=True`.

**How it works:**
- When `DEBUG=True` (development): Browser caching disabled
- When `DEBUG=False` (production): Normal caching enabled

**Headers sent in DEBUG mode:**
```
Cache-Control: no-cache, no-store, must-revalidate, max-age=0
Pragma: no-cache
Expires: 0
```

**Restart Gunicorn to apply:**
```bash
# Stop current Gunicorn
pkill -f gunicorn

# Start fresh
gunicorn config.wsgi:application -c gunicorn.conf.py --workers 1 --reload
```

The `--reload` flag makes Gunicorn auto-restart when code changes.

---

## 📦 Static Files & Collectstatic

### Why Collectstatic is Required

Django uses **two** static file locations:
1. **Development**: `static/` folders (served by Django runserver)
2. **Production**: `staticfiles/` (served by WhiteNoise/Nginx)

When using Gunicorn (production mode), static files are served from `staticfiles/`.

### When to Run Collectstatic

Run this command **every time** you update CSS/JS files:

```bash
python manage.py collectstatic --noinput
```

**What it does:**
- Copies `static/css/*.css`, `static/js/*.js` → `staticfiles/`
- Adds version hashes (e.g., `style.abc123.css`) for cache-busting
- Used by WhiteNoise to serve files efficiently

### Automatic Cache Busting (Production)

Django's `ManifestStaticFilesStorage` (via WhiteNoise) automatically:
1. Appends content hash to filenames: `style.css` → `style.abc123.css`
2. Updates template references automatically
3. Browser loads new version when file changes

**You don't need to manually version files!**

---

## 🔄 Complete Workflow for Changes

### Updating CSS/JS Files

```bash
# 1. Edit your file
vim static/css/style.css

# 2. Collect static files
python manage.py collectstatic --noinput

# 3. If Gunicorn is running, it will auto-reload (if --reload flag is set)
# OR manually restart:
pkill -f gunicorn
gunicorn config.wsgi:application -c gunicorn.conf.py --workers 1 --reload

# 4. Hard refresh browser (Ctrl+Shift+R)
```

### Updating Templates

```bash
# 1. Edit template
vim templates/base.html

# 2. Gunicorn auto-reloads (if --reload flag set)
# OR manually restart if needed

# 3. Refresh browser (F5 or Ctrl+Shift+R)
```

### Updating Python Code (Models/Views)

```bash
# 1. Edit code
vim apps/products/views.py

# 2. If models changed, run migrations
python manage.py makemigrations
python manage.py migrate

# 3. Gunicorn auto-reloads (if --reload flag set)
# OR manually restart

# 4. Refresh browser
```

---

## 🎯 Different Cache Types Explained

### 1. Browser Cache (HTML/CSS/JS/Images)
**What**: Browser stores static files locally
**Control**: 
- Dev: `NoCacheMiddleware` disables (when DEBUG=True)
- Prod: Version hashing via WhiteNoise
**Clear**: Hard refresh (Ctrl+Shift+R)

### 2. Django Cache (Database queries, etc.)
**What**: Server-side cache (LocMemCache in dev, Redis in prod)
**Location**: `config/settings.py` → `CACHES`
**Clear**:
```python
python manage.py shell
>>> from django.core.cache import cache
>>> cache.clear()
```

### 3. Static Files Cache (collectstatic)
**What**: Copied files in `staticfiles/`
**Clear**:
```bash
rm -rf staticfiles/
python manage.py collectstatic --noinput
```

### 4. Python Bytecode Cache (`__pycache__`)
**What**: Compiled `.pyc` files
**Clear**:
```bash
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
```

---

## ⚙️ Configuration Reference

### Current Middleware (settings.py)

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'config.middleware.NoCacheMiddleware',  # ← Disables cache in DEBUG mode
    'config.middleware.ContentSecurityPolicyMiddleware',
    # ... other middleware
]
```

### Cache Settings

```python
# Development (default)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'daisysites-cache',
    }
}

# Production (set via environment variables)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

### Static Files Settings

```python
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
        # ↑ Adds version hashes + compression
    },
}
```

---

## 🐛 Troubleshooting

### "My CSS changes aren't showing"

**Solution:**
```bash
# 1. Run collectstatic
python manage.py collectstatic --noinput

# 2. Restart Gunicorn
pkill -f gunicorn
gunicorn config.wsgi:application -c gunicorn.conf.py --workers 1 --reload

# 3. Hard refresh browser
# Windows/Linux: Ctrl + Shift + R
# Mac: Cmd + Shift + R
```

### "Browser still shows old version"

**Solution:**
1. Open DevTools (F12)
2. Right-click the refresh button
3. Select "Empty Cache and Hard Reload"

Or:
```bash
# Clear browser cache completely
# Chrome: Settings → Privacy → Clear browsing data
```

### "Changes work in Chrome but not Firefox"

**Solution:**
- Each browser has its own cache
- Hard refresh in **each** browser separately
- Or use DevTools "Disable cache" in both

### "Production site showing old version"

**Checklist:**
1. ✅ Ran `collectstatic`?
2. ✅ Restarted web server (Gunicorn/uWSGI)?
3. ✅ Cleared CDN cache (if using Cloudflare/CloudFront)?
4. ✅ Checked if load balancer has caching?
5. ✅ Hard refreshed browser?

---

## 🚀 Gunicorn with Auto-Reload

### Start Gunicorn with auto-reload (Development)

```bash
gunicorn config.wsgi:application \
    -c gunicorn.conf.py \
    --workers 1 \
    --reload \
    --reload-extra-file templates/ \
    --reload-extra-file static/
```

**Benefits:**
- `--reload`: Auto-restarts when Python code changes
- `--reload-extra-file`: Watches templates/static folders
- `--workers 1`: Single worker (avoid conflicts during dev)

### Production (No auto-reload)

```bash
gunicorn config.wsgi:application \
    -c gunicorn.conf.py \
    --workers 4 \
    --timeout 60 \
    --bind 0.0.0.0:8000
```

---

## 📚 Summary

| Scenario | Solution |
|----------|----------|
| **Quick reload during dev** | Hard refresh: `Ctrl+Shift+R` |
| **Constant reloading** | DevTools → Network → "Disable cache" |
| **Updated CSS/JS** | `collectstatic` + restart Gunicorn + hard refresh |
| **Updated Python code** | Auto-reload (if `--reload` flag) or restart Gunicorn |
| **Updated templates** | Auto-reload or restart Gunicorn |
| **Clear all caches** | `rm -rf staticfiles/ && collectstatic` |

---

## ✅ Recommended Development Setup

1. **Enable DevTools cache disable** (keeps cache off while coding)
2. **Use Gunicorn with `--reload`** (auto-restart on changes)
3. **Run `collectstatic` after CSS/JS changes** (updates static files)
4. **Hard refresh when needed** (`Ctrl+Shift+R`)

With these settings, your development workflow will be smooth and changes will appear immediately!

---

**Related Files:**
- Middleware: `config/middleware.py` → `NoCacheMiddleware`
- Settings: `config/settings.py` → `MIDDLEWARE`, `CACHES`, `STORAGES`
- Gunicorn config: `gunicorn.conf.py`
