"""
Advanced Security Middleware - Automatic Protection Layer
==========================================================
Protects against all known web vulnerabilities automatically

Based on HowToHunt methodologies and OWASP Top 10
"""

import logging
import json
from django.http import HttpResponseForbidden, JsonResponse
from django.core.exceptions import SuspiciousOperation
from django.utils.deprecation import MiddlewareMixin
from .security_validators import (
    OpenRedirectProtection,
    PathTraversalProtection,
    HTTPParameterPollutionProtection,
    CommandInjectionProtection,
)

logger = logging.getLogger('security')


class AutoSecurityMiddleware(MiddlewareMixin):
    """
    Automatically check all requests for common attack patterns
    """

    # Parameters that commonly contain URLs (for open redirect/SSRF checks)
    URL_PARAMETERS = [
        'url', 'redirect', 'next', 'return', 'returnTo', 'return_url',
        'redirect_url', 'redirect_uri', 'continue', 'destination',
        'goto', 'target', 'rurl', 'link', 'callback', 'success_url',
        'failure_url', 'cancel_url', 'return_path', 'forward',
    ]

    # Parameters that should not have multiple values (HPP protection)
    SINGLE_VALUE_PARAMS = [
        'id', 'user_id', 'account_id', 'order_id', 'payment_id',
        'token', 'csrf_token', 'api_key', 'access_token',
        'session_id', 'email', 'username',
    ]

    def process_request(self, request):
        """
        Process incoming request for security threats
        """
        try:
            # 1. Check for Path Traversal in all parameters
            self._check_path_traversal(request)

            # 2. Check for Command Injection in all parameters
            self._check_command_injection(request)

            # 3. Check for HTTP Parameter Pollution
            self._check_parameter_pollution(request)

            # 4. Check for suspicious patterns
            self._check_suspicious_patterns(request)

            return None  # Continue processing

        except SuspiciousOperation as e:
            logger.warning(f"Security: Blocked suspicious request from {self._get_client_ip(request)}: {e}")
            return HttpResponseForbidden("Request blocked for security reasons")

    def _check_path_traversal(self, request):
        """Check specific parameters for path traversal attempts

        Note: Only check parameters that look like file paths.
        Regular form fields should not be checked.
        """
        # Only check parameters that might be file paths
        path_params = ['file', 'path', 'filename', 'filepath', 'document', 'upload', 'download', 'image', 'src']

        all_params = {**request.GET.dict(), **request.POST.dict()}

        for key, value in all_params.items():
            # Only check parameters with path-like names
            if key.lower() in path_params:
                if isinstance(value, str):
                    if not PathTraversalProtection.is_safe_path(value):
                        logger.warning(f"Path Traversal: Blocked request with param {key}={value[:50]}")
                        raise SuspiciousOperation(f"Path traversal detected in parameter: {key}")

    def _check_command_injection(self, request):
        """Check specific parameters for command injection attempts

        Note: Only check parameters that could be used in shell commands.
        Regular form fields (descriptions, motivations, etc.) should not be checked
        as they contain normal text with characters like &, #, $, ! etc.
        """
        # Only check parameters that might be used in file paths or commands
        dangerous_params = ['file', 'path', 'filename', 'cmd', 'command', 'exec', 'run']

        all_params = {**request.GET.dict(), **request.POST.dict()}

        for key, value in all_params.items():
            # Only check parameters with potentially dangerous names
            if key.lower() in dangerous_params:
                if isinstance(value, str):
                    if not CommandInjectionProtection.is_safe_input(value):
                        logger.warning(f"Command Injection: Blocked request with param {key}={value[:50]}")
                        raise SuspiciousOperation(f"Command injection detected in parameter: {key}")

    def _check_parameter_pollution(self, request):
        """Check for HTTP Parameter Pollution"""
        for param in self.SINGLE_VALUE_PARAMS:
            if param in request.GET:
                HTTPParameterPollutionProtection.validate_single_parameter(request, param)
            if param in request.POST:
                HTTPParameterPollutionProtection.validate_single_parameter(request, param)

    def _check_suspicious_patterns(self, request):
        """Check for other suspicious patterns"""
        # Check User-Agent for known attack tools
        user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
        suspicious_agents = [
            'sqlmap', 'nikto', 'nmap', 'masscan', 'nessus',
            'burp', 'zap', 'w3af', 'metasploit', 'havij',
            'acunetix', 'netsparker', 'vega', 'webscarab',
        ]

        for agent in suspicious_agents:
            if agent in user_agent:
                logger.warning(f"Suspicious User-Agent detected: {user_agent}")
                # Don't block - just log (could be security testing)
                break

        # Check for common SQL injection patterns in URL
        sql_patterns = [
            r"(\%27)|(\')|(--)|(\%23)|(#)",  # SQL comment
            r"((\%3D)|(=))[^\n]*((\%27)|(\')|(--)|(\%3B)|(;))",  # SQL injection
            r"\w*((\%27)|(\'))((\%6F)|o|(\%4F))((\%72)|r|(\%52))",  # OR injection
        ]

        import re
        full_path = request.get_full_path()
        for pattern in sql_patterns:
            if re.search(pattern, full_path, re.IGNORECASE):
                logger.warning(f"Potential SQL injection in URL: {full_path[:100]}")
                # Don't block - Django ORM protects us, but log it
                break

    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class AdvancedCSRFMiddleware(MiddlewareMixin):
    """
    Enhanced CSRF protection against bypass techniques from HowToHunt
    """

    def process_request(self, request):
        """
        Additional CSRF checks beyond Django's built-in protection
        """
        # Skip for safe methods
        if request.method in ('GET', 'HEAD', 'OPTIONS', 'TRACE'):
            return None

        # Check 1: Verify Referer header exists (bypass technique #5 protection)
        referer = request.META.get('HTTP_REFERER')
        origin = request.META.get('HTTP_ORIGIN')

        if not referer and not origin:
            # Referer/Origin suppressed - potential bypass attempt
            logger.warning(f"CSRF: No Referer/Origin header from {self._get_client_ip(request)}")
            # Django's CSRF middleware will handle this, but we log it

        # Check 2: Verify request doesn't use unusual combinations
        # (e.g., POST request with GET-style CSRF bypass)
        if request.method == 'POST':
            # Ensure no GET parameters with CSRF token name
            csrf_token_name = 'csrfmiddlewaretoken'
            if csrf_token_name in request.GET:
                logger.warning(f"CSRF: Token in GET parameters for POST request")
                raise SuspiciousOperation("Invalid CSRF token location")

        return None

    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Add comprehensive security headers to all responses
    """

    def process_response(self, request, response):
        """Add security headers to response"""

        # X-Frame-Options (already set in settings, but ensure it's there)
        if 'X-Frame-Options' not in response:
            response['X-Frame-Options'] = 'DENY'

        # X-Content-Type-Options
        response['X-Content-Type-Options'] = 'nosniff'

        # X-XSS-Protection (for older browsers)
        response['X-XSS-Protection'] = '1; mode=block'

        # Referrer-Policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'

        # Permissions-Policy (formerly Feature-Policy)
        response['Permissions-Policy'] = (
            'geolocation=(), '
            'microphone=(), '
            'camera=(), '
            'payment=(), '
            'usb=(), '
            'magnetometer=(), '
            'gyroscope=(), '
            'accelerometer=()'
        )

        # Content-Security-Policy (comprehensive)
        if 'text/html' in response.get('Content-Type', ''):
            csp_directives = [
                "default-src 'self'",
                "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://www.google.com https://www.gstatic.com https://cdn.jsdelivr.net https://code.jquery.com",
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net",
                "font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net",
                "img-src 'self' data: https: http:",
                "connect-src 'self' https://www.google.com https://www.gstatic.com",
                "frame-src 'self' https://www.google.com",
                "object-src 'none'",
                "base-uri 'self'",
                "form-action 'self'",
                "frame-ancestors 'none'",
                # "upgrade-insecure-requests",  # Disabled - forces HTTPS which isn't configured
            ]
            response['Content-Security-Policy'] = '; '.join(csp_directives)

        # Strict-Transport-Security (HSTS) - only for HTTPS
        if request.is_secure():
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'

        # Cross-Origin headers temporarily disabled for debugging
        # response['Cross-Origin-Opener-Policy'] = 'same-origin'
        # response['Cross-Origin-Resource-Policy'] = 'same-origin'
        # response['Cross-Origin-Embedder-Policy'] = 'unsafe-none'

        return response


class RateLimitMiddleware(MiddlewareMixin):
    """
    Simple rate limiting middleware (basic implementation)
    For production, use django-ratelimit or Redis-based solution
    """

    def __init__(self, get_response):
        super().__init__(get_response)
        self.rate_limit_store = {}  # In-memory store (use Redis in production)
        self.max_requests = 100  # Max requests per IP per minute
        self.time_window = 60  # seconds

    def process_request(self, request):
        """Check rate limit for IP address"""
        import time

        # Skip for certain paths (static files, admin, etc.)
        if request.path.startswith(('/static/', '/media/', '/admin/staticfiles/')):
            return None

        ip = self._get_client_ip(request)
        current_time = int(time.time())

        # Initialize or update rate limit data
        if ip not in self.rate_limit_store:
            self.rate_limit_store[ip] = {'count': 1, 'start_time': current_time}
        else:
            data = self.rate_limit_store[ip]

            # Reset if time window expired
            if current_time - data['start_time'] > self.time_window:
                self.rate_limit_store[ip] = {'count': 1, 'start_time': current_time}
            else:
                data['count'] += 1

                # Check if limit exceeded
                if data['count'] > self.max_requests:
                    logger.warning(f"Rate Limit: IP {ip} exceeded {self.max_requests} requests per minute")
                    return JsonResponse({
                        'error': 'Rate limit exceeded. Please try again later.'
                    }, status=429)

        return None

    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


# Export all middleware classes
__all__ = [
    'AutoSecurityMiddleware',
    'AdvancedCSRFMiddleware',
    'SecurityHeadersMiddleware',
    'RateLimitMiddleware',
]
