"""
Production-Grade Security Middleware for India Chamber
Implements advanced security features including rate limiting, logging, and attack prevention
"""

from django.core.cache import cache
from django.http import HttpResponseForbidden, JsonResponse
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
import logging
import hashlib
from datetime import datetime

logger = logging.getLogger('security')


class RateLimitMiddleware(MiddlewareMixin):
    """
    Advanced rate limiting middleware to prevent brute force and DDoS attacks
    """

    # Rate limits per endpoint (requests per minute)
    RATE_LIMITS = {
        '/auth/login/': 30,  # 30 login attempts per minute
        '/auth/signup/': 20,  # 20 signups per minute
        '/auth/forgot-password/': 20,  # 20 password reset requests per minute
        '/contact/': 30,  # 30 contact form submissions per minute
        '/join/': 20,  # 20 membership applications per minute
        '/platforms/ref-registration/': 20,  # 20 REF registrations per minute
    }

    # Global rate limit (requests per minute for any endpoint)
    GLOBAL_RATE_LIMIT = 300  # 300 requests per minute (5 per second)

    def process_request(self, request):
        """Check rate limits before processing request"""

        # Skip rate limiting for admin and static files
        if request.path.startswith('/admin/') or request.path.startswith('/static/'):
            return None

        # Get client IP
        ip = self.get_client_ip(request)

        # Check endpoint-specific rate limit
        for endpoint, limit in self.RATE_LIMITS.items():
            if request.path.startswith(endpoint):
                cache_key = f'ratelimit:{ip}:{endpoint}'
                count = cache.get(cache_key, 0)

                if count >= limit:
                    logger.warning(
                        f"Rate limit exceeded for IP {ip} on endpoint {endpoint}. "
                        f"Attempts: {count}/{limit}"
                    )
                    return HttpResponseForbidden(
                        "Rate limit exceeded. Please try again after a minute.",
                        content_type="text/plain"
                    )

                # Increment counter
                cache.set(cache_key, count + 1, 60)  # 60 seconds expiry

        # Check global rate limit
        global_cache_key = f'ratelimit:global:{ip}'
        global_count = cache.get(global_cache_key, 0)

        if global_count >= self.GLOBAL_RATE_LIMIT:
            logger.warning(
                f"Global rate limit exceeded for IP {ip}. "
                f"Attempts: {global_count}/{self.GLOBAL_RATE_LIMIT}"
            )
            return HttpResponseForbidden(
                "Too many requests. Please slow down.",
                content_type="text/plain"
            )

        cache.set(global_cache_key, global_count + 1, 60)

        return None

    def get_client_ip(self, request):
        """Get real client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
        return ip


class SecurityLoggingMiddleware(MiddlewareMixin):
    """
    Log all security-sensitive operations
    """

    SENSITIVE_PATHS = [
        '/auth/login/',
        '/auth/signup/',
        '/auth/forgot-password/',
        '/auth/reset-password/',
        '/admin/',
    ]

    def process_request(self, request):
        """Log security-sensitive requests"""

        # Check if this is a sensitive path
        for path in self.SENSITIVE_PATHS:
            if request.path.startswith(path):
                logger.info(
                    f"Security Event: {request.method} {request.path} "
                    f"from IP {self.get_client_ip(request)} "
                    f"at {datetime.now().isoformat()}"
                )
                break

        return None

    def process_response(self, request, response):
        """Log failed authentication attempts"""

        # Log failed logins (status 400 or messages with "Invalid")
        if request.path.startswith('/auth/login/') and response.status_code in [200, 302]:
            # Check if login failed by looking at messages
            if hasattr(request, '_messages'):
                messages_list = list(request._messages)
                for message in messages_list:
                    if 'Invalid' in str(message) or 'incorrect' in str(message).lower():
                        logger.warning(
                            f"Failed login attempt from IP {self.get_client_ip(request)} "
                            f"at {datetime.now().isoformat()}"
                        )

        return response

    def get_client_ip(self, request):
        """Get real client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
        return ip


class HoneypotMiddleware(MiddlewareMixin):
    """
    Detect and block bots using honeypot fields
    """

    def process_request(self, request):
        """Check for honeypot field in POST requests"""

        if request.method == 'POST':
            # Check for honeypot field (should be empty if filled by human)
            honeypot = request.POST.get('website', '')  # Common honeypot field name

            if honeypot:
                # Bot detected!
                ip = self.get_client_ip(request)
                logger.error(
                    f"BOT DETECTED! Honeypot field filled by IP {ip}. "
                    f"Value: {honeypot[:50]}"
                )

                # Block this IP for 24 hours
                cache.set(f'blocked_ip:{ip}', True, 86400)

                return HttpResponseForbidden(
                    "Access denied.",
                    content_type="text/plain"
                )

        # Check if IP is blocked
        ip = self.get_client_ip(request)
        if cache.get(f'blocked_ip:{ip}'):
            logger.warning(f"Blocked IP {ip} attempted access")
            return HttpResponseForbidden(
                "Access denied.",
                content_type="text/plain"
            )

        return None

    def get_client_ip(self, request):
        """Get real client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
        return ip


class SuspiciousOperationMiddleware(MiddlewareMixin):
    """
    Detect and block suspicious operations like SQL injection attempts
    """

    # Common SQL injection patterns
    SQL_PATTERNS = [
        "' OR '1'='1",
        "' OR 1=1--",
        "UNION SELECT",
        "DROP TABLE",
        "INSERT INTO",
        "DELETE FROM",
        "<script>",
        "javascript:",
        "onerror=",
        "onload=",
    ]

    def process_request(self, request):
        """Check for malicious patterns in request"""

        # Check GET parameters
        for key, value in request.GET.items():
            if self.is_suspicious(value):
                return self.block_request(request, f"Suspicious GET parameter: {key}")

        # Check POST parameters
        if request.method == 'POST':
            for key, value in request.POST.items():
                if isinstance(value, str) and self.is_suspicious(value):
                    return self.block_request(request, f"Suspicious POST parameter: {key}")

        return None

    def is_suspicious(self, value):
        """Check if value contains suspicious patterns"""
        value_upper = value.upper()
        for pattern in self.SQL_PATTERNS:
            if pattern.upper() in value_upper:
                return True
        return False

    def block_request(self, request, reason):
        """Block suspicious request"""
        ip = self.get_client_ip(request)
        logger.error(
            f"ATTACK DETECTED! IP: {ip} | Reason: {reason} | "
            f"Path: {request.path} | Time: {datetime.now().isoformat()}"
        )

        # Block IP for 1 hour
        cache.set(f'blocked_ip:{ip}', True, 3600)

        return HttpResponseForbidden(
            "Suspicious activity detected. Access denied.",
            content_type="text/plain"
        )

    def get_client_ip(self, request):
        """Get real client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
        return ip
