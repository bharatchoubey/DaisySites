"""
Custom security middleware for DaisySites.
"""

from django.conf import settings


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
