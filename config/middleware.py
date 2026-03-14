"""
Custom security middleware for DaisySites.
"""

from django.conf import settings


class SmartCacheMiddleware:
    """
    Smart browser caching middleware with corruption handling.
    - Cache content for 48 hours (172800 seconds)
    - Revalidate with server to ensure latest version
    - Only applies to HTML pages (not static files - WhiteNoise handles those)
    - Includes cache corruption prevention via ETags and validation
    
    Add to MIDDLEWARE in settings.py (after SecurityMiddleware):
        'config.middleware.SmartCacheMiddleware',
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        try:
            response = self.get_response(request)
            
            # Only cache HTML responses (not static files, API, etc.)
            content_type = response.get('Content-Type', '')
            if 'text/html' in content_type and response.status_code == 200:
                # Cache for 48 hours (172800 seconds)
                # 'public' = can be cached by browser and proxies
                # 'must-revalidate' = must check with server when cache expires
                # 'max-age=172800' = cache for 48 hours
                # 'stale-if-error=86400' = if server error, use stale cache for 24h
                response['Cache-Control'] = 'public, must-revalidate, max-age=172800, stale-if-error=86400'
                
                # Set Expires header (48 hours from now)
                from datetime import datetime, timedelta
                try:
                    expires = datetime.utcnow() + timedelta(hours=48)
                    response['Expires'] = expires.strftime('%a, %d %b %Y %H:%M:%S GMT')
                except Exception:
                    # Fallback if datetime computation fails
                    response['Expires'] = 'Wed, 02 Feb 2026 00:00:00 GMT'
                
                # Add ETag for content validation (prevents serving corrupted cache)
                # Django automatically generates ETags, but we ensure it's set
                if not response.get('ETag'):
                    import hashlib
                    content_hash = hashlib.md5(response.content).hexdigest()
                    response['ETag'] = f'"{content_hash}"'
                
                # Add Vary header to ensure correct cache per user state
                vary_headers = response.get('Vary', '').split(',')
                if 'Cookie' not in vary_headers:
                    vary_headers.append('Cookie')
                response['Vary'] = ','.join(h.strip() for h in vary_headers if h.strip())
            
            return response
        
        except Exception as e:
            # If cache header generation fails, return response without cache headers
            # This ensures the site still works even if caching fails
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'Cache middleware error: {e}')
            return response if 'response' in locals() else self.get_response(request)


class ContentSecurityPolicyMiddleware:
    """
    Adds Content-Security-Policy header to all responses.
    CSP is the strongest defense against XSS attacks.
    
    In DEBUG mode, uses Content-Security-Policy-Report-Only (logs violations but doesn't block).
    In production, uses Content-Security-Policy (enforces the policy).
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Build CSP policy
        csp_directives = [
            # Default: only allow same-origin
            "default-src 'self'",
            
            # Scripts: self + CDN + inline (needed for Materialize init and inline scripts)
            "script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com",
            
            # Styles: self + CDN + Google Fonts + inline (needed for Materialize)
            "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://fonts.googleapis.com",
            
            # Fonts: self + CDN + Google Fonts
            "font-src 'self' https://cdnjs.cloudflare.com https://fonts.gstatic.com",
            
            # Images: self + data URIs + HTTPS only
            "img-src 'self' data: https:",
            
            # Connections (AJAX): same-origin only
            "connect-src 'self'",
            
            # Frames: none
            "frame-src 'none'",
            
            # Object/embed: none
            "object-src 'none'",
            
            # Base URI: self only (prevents base tag injection)
            "base-uri 'self'",
            
            # Form actions: self only
            "form-action 'self'",
        ]
        
        csp_value = '; '.join(csp_directives)
        
        # In DEBUG mode, use Report-Only (logs but doesn't block)
        # In production, enforce the policy
        if settings.DEBUG:
            response['Content-Security-Policy-Report-Only'] = csp_value
        else:
            response['Content-Security-Policy'] = csp_value
        
        return response

