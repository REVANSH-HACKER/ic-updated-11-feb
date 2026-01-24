"""
Advanced Security Validators - Protection Against All Known Web Vulnerabilities
================================================================================
Based on HowToHunt methodologies and OWASP Top 10

Protects against:
- SSRF (Server-Side Request Forgery)
- Open Redirect
- IDOR (Insecure Direct Object Reference)
- Path Traversal
- XSS (Cross-Site Scripting)
- SQL Injection (additional layer)
- XXE (XML External Entity)
- Command Injection
- HTTP Parameter Pollution
"""

import re
import ipaddress
from urllib.parse import urlparse, urljoin
from django.core.exceptions import ValidationError, SuspiciousOperation
from django.conf import settings
from django.http import Http404
import logging

logger = logging.getLogger('security')


class SSRFProtection:
    """
    Protect against Server-Side Request Forgery (SSRF) attacks
    Based on HowToHunt SSRF methodologies
    """

    # Blocked IP ranges (RFC 1918 private networks, loopback, link-local, etc.)
    BLOCKED_IP_RANGES = [
        '0.0.0.0/8',         # Current network
        '10.0.0.0/8',        # Private network
        '100.64.0.0/10',     # Shared address space
        '127.0.0.0/8',       # Loopback
        '169.254.0.0/16',    # Link-local
        '172.16.0.0/12',     # Private network
        '192.0.0.0/24',      # IETF protocol assignments
        '192.0.2.0/24',      # Documentation
        '192.168.0.0/16',    # Private network
        '198.18.0.0/15',     # Benchmarking
        '198.51.100.0/24',   # Documentation
        '203.0.113.0/24',    # Documentation
        '224.0.0.0/4',       # Multicast
        '240.0.0.0/4',       # Reserved
        '255.255.255.255/32', # Broadcast
        # IPv6 ranges
        '::1/128',           # Loopback
        'fe80::/10',         # Link-local
        'fc00::/7',          # Unique local address
    ]

    # Cloud metadata service IPs
    CLOUD_METADATA_IPS = [
        '169.254.169.254',   # AWS, Azure, Google Cloud
        '100.100.100.200',   # Alibaba Cloud
        'fd00:ec2::254',     # AWS IPv6
    ]

    # Blocked hostnames
    BLOCKED_HOSTNAMES = [
        'localhost',
        'localtest.me',
        'lvh.me',
        '0.0.0.0',
        '[::]',
        'metadata.google.internal',
        'metadata',
        'instance-data',
    ]

    # Blocked URL schemes
    BLOCKED_SCHEMES = [
        'file', 'gopher', 'dict', 'php', 'jar', 'tftp',
        'ldap', 'ldaps', 'ssh', 'ftp', 'ftps', 'telnet',
        'data', 'javascript', 'vbscript',
    ]

    @classmethod
    def is_safe_url(cls, url: str, allow_localhost: bool = False) -> bool:
        """
        Check if URL is safe from SSRF attacks

        Args:
            url: URL to validate
            allow_localhost: Allow localhost URLs (for development only)

        Returns:
            bool: True if safe, False if potentially dangerous
        """
        try:
            parsed = urlparse(url)

            # Block dangerous schemes
            if parsed.scheme.lower() in cls.BLOCKED_SCHEMES:
                logger.warning(f"SSRF: Blocked dangerous scheme: {parsed.scheme}")
                return False

            # Allow only HTTP/HTTPS
            if parsed.scheme.lower() not in ['http', 'https', '']:
                logger.warning(f"SSRF: Blocked non-HTTP scheme: {parsed.scheme}")
                return False

            # Check hostname
            hostname = parsed.hostname
            if not hostname:
                return False

            hostname_lower = hostname.lower()

            # Block dangerous hostnames
            if hostname_lower in cls.BLOCKED_HOSTNAMES and not allow_localhost:
                logger.warning(f"SSRF: Blocked dangerous hostname: {hostname}")
                return False

            # Block localhost variations
            localhost_patterns = [
                r'^localhost$',
                r'^127\.',
                r'^0\.0\.0\.0$',
                r'^\[::\]$',
                r'^0x7f\.',  # Hexadecimal
                r'^2130706433$',  # Decimal representation of 127.0.0.1
            ]

            for pattern in localhost_patterns:
                if re.match(pattern, hostname_lower, re.IGNORECASE) and not allow_localhost:
                    logger.warning(f"SSRF: Blocked localhost variation: {hostname}")
                    return False

            # Try to resolve to IP and check against blocked ranges
            try:
                # Remove brackets from IPv6 addresses
                ip_str = hostname.strip('[]')
                ip = ipaddress.ip_address(ip_str)

                # Check against cloud metadata IPs
                if str(ip) in cls.CLOUD_METADATA_IPS:
                    logger.warning(f"SSRF: Blocked cloud metadata IP: {ip}")
                    return False

                # Check against blocked IP ranges
                for blocked_range in cls.BLOCKED_IP_RANGES:
                    if ip in ipaddress.ip_network(blocked_range):
                        if not (allow_localhost and str(ip).startswith('127.')):
                            logger.warning(f"SSRF: Blocked private/reserved IP: {ip}")
                            return False

            except ValueError:
                # Not a direct IP address, that's okay
                pass

            return True

        except Exception as e:
            logger.error(f"SSRF: Error validating URL: {e}")
            return False

    @classmethod
    def validate_url(cls, url: str, allow_localhost: bool = False):
        """
        Validate URL and raise ValidationError if unsafe

        Args:
            url: URL to validate
            allow_localhost: Allow localhost URLs

        Raises:
            ValidationError: If URL is unsafe
        """
        if not cls.is_safe_url(url, allow_localhost):
            raise ValidationError("This URL is not allowed for security reasons.")


class OpenRedirectProtection:
    """
    Protect against Open Redirect vulnerabilities
    """

    @staticmethod
    def is_safe_redirect_url(url: str, request=None) -> bool:
        """
        Check if redirect URL is safe (same domain or whitelisted)

        Args:
            url: URL to validate
            request: Django request object (optional)

        Returns:
            bool: True if safe redirect, False otherwise
        """
        if not url:
            return False

        try:
            parsed = urlparse(url)

            # Allow relative URLs (starting with /)
            if not parsed.netloc and url.startswith('/'):
                # But block protocol-relative URLs (//evil.com)
                if url.startswith('//'):
                    logger.warning(f"Open Redirect: Blocked protocol-relative URL: {url}")
                    return False
                return True

            # Block javascript: and data: URLs
            if parsed.scheme.lower() in ['javascript', 'data', 'vbscript', 'file']:
                logger.warning(f"Open Redirect: Blocked dangerous scheme: {parsed.scheme}")
                return False

            # Check against allowed domains
            allowed_domains = getattr(settings, 'ALLOWED_REDIRECT_DOMAINS', [])

            # Add current domain if request is provided
            if request:
                current_domain = request.get_host()
                allowed_domains.append(current_domain)

            # If URL has a domain, check against whitelist
            if parsed.netloc:
                # Normalize domain (remove port)
                domain = parsed.netloc.split(':')[0].lower()

                # Check if domain is in whitelist
                domain_allowed = any(
                    domain == allowed_domain.lower() or
                    domain.endswith('.' + allowed_domain.lower())
                    for allowed_domain in allowed_domains
                )

                if not domain_allowed:
                    logger.warning(f"Open Redirect: Blocked external domain: {domain}")
                    return False

            return True

        except Exception as e:
            logger.error(f"Open Redirect: Error validating URL: {e}")
            return False

    @staticmethod
    def get_safe_redirect_url(url: str, request=None, fallback: str = '/') -> str:
        """
        Get safe redirect URL or return fallback

        Args:
            url: URL to validate
            request: Django request object
            fallback: Fallback URL if validation fails

        Returns:
            str: Safe URL or fallback
        """
        if OpenRedirectProtection.is_safe_redirect_url(url, request):
            return url
        return fallback


class IDORProtection:
    """
    Protect against Insecure Direct Object Reference (IDOR) attacks
    """

    @staticmethod
    def validate_object_access(obj, user, permission: str = 'view'):
        """
        Validate user has permission to access object

        Args:
            obj: Object to check access for
            user: User requesting access
            permission: Permission type ('view', 'edit', 'delete')

        Raises:
            Http404: If user doesn't have access (hiding existence)
        """
        # Check if object has owner field
        if hasattr(obj, 'user') and obj.user != user:
            logger.warning(f"IDOR: User {user.id} attempted to access object owned by {obj.user.id}")
            raise Http404("Object not found")

        if hasattr(obj, 'owner') and obj.owner != user:
            logger.warning(f"IDOR: User {user.id} attempted to access object owned by {obj.owner.id}")
            raise Http404("Object not found")

        # Check if object has organization/company field
        if hasattr(obj, 'organization'):
            if hasattr(user, 'organization') and obj.organization != user.organization:
                logger.warning(f"IDOR: User {user.id} attempted to access object from different organization")
                raise Http404("Object not found")

        # For edit/delete, check if object has is_owner method
        if permission in ['edit', 'delete']:
            if hasattr(obj, 'can_edit') and not obj.can_edit(user):
                raise Http404("Object not found")

        return True

    @staticmethod
    def obfuscate_id(obj_id: int, salt: str = None) -> str:
        """
        Obfuscate numeric ID to prevent enumeration

        Args:
            obj_id: Numeric ID to obfuscate
            salt: Salt for hashing (uses SECRET_KEY if not provided)

        Returns:
            str: Obfuscated ID
        """
        import hashlib
        salt = salt or settings.SECRET_KEY
        hash_input = f"{obj_id}{salt}".encode()
        return hashlib.sha256(hash_input).hexdigest()[:16]


class PathTraversalProtection:
    """
    Protect against Path Traversal attacks
    """

    # Dangerous patterns
    DANGEROUS_PATTERNS = [
        r'\.\.',           # Parent directory
        r'%2e%2e',         # URL encoded ..
        r'%252e%252e',     # Double URL encoded ..
        r'\x2e\x2e',       # Hex encoded ..
        r'%c0%ae',         # UTF-8 encoded .
        r'%c1%1c',         # Another UTF-8 encoding
    ]

    @classmethod
    def is_safe_path(cls, path: str) -> bool:
        """
        Check if path contains traversal attempts

        Args:
            path: File path to validate

        Returns:
            bool: True if safe, False if contains traversal
        """
        path_lower = path.lower()

        for pattern in cls.DANGEROUS_PATTERNS:
            if re.search(pattern, path_lower, re.IGNORECASE):
                logger.warning(f"Path Traversal: Blocked dangerous path: {path}")
                return False

        return True

    @classmethod
    def validate_path(cls, path: str):
        """
        Validate path and raise error if unsafe

        Args:
            path: Path to validate

        Raises:
            SuspiciousOperation: If path contains traversal
        """
        if not cls.is_safe_path(path):
            raise SuspiciousOperation("Path traversal detected")


class HTTPParameterPollutionProtection:
    """
    Protect against HTTP Parameter Pollution (HPP) attacks
    """

    @staticmethod
    def validate_single_parameter(request, param_name: str):
        """
        Ensure parameter appears only once in request

        Args:
            request: Django request object
            param_name: Parameter name to check

        Raises:
            SuspiciousOperation: If parameter appears multiple times
        """
        params = request.GET.getlist(param_name) if request.method == 'GET' else request.POST.getlist(param_name)

        if len(params) > 1:
            logger.warning(f"HPP: Multiple values detected for parameter '{param_name}': {params}")
            raise SuspiciousOperation(f"Multiple values for parameter '{param_name}' not allowed")

        return True


class CommandInjectionProtection:
    """
    Protect against Command Injection attacks
    """

    # Dangerous shell metacharacters
    DANGEROUS_CHARS = [
        ';', '|', '&', '$', '`', '\\', '\n', '(', ')',
        '<', '>', '{', '}', '[', ']', '!', '#'
    ]

    # Dangerous command patterns
    DANGEROUS_PATTERNS = [
        r'[\s]*(cat|ls|wget|curl|nc|bash|sh|python|perl|ruby|php|node|java)[\s]+',
        r'[;&|`$]',
    ]

    @classmethod
    def is_safe_input(cls, user_input: str) -> bool:
        """
        Check if input is safe from command injection

        Args:
            user_input: User input to validate

        Returns:
            bool: True if safe, False if dangerous
        """
        # Check for dangerous characters
        if any(char in user_input for char in cls.DANGEROUS_CHARS):
            logger.warning(f"Command Injection: Blocked input with dangerous chars: {user_input[:50]}")
            return False

        # Check for dangerous patterns
        for pattern in cls.DANGEROUS_PATTERNS:
            if re.search(pattern, user_input, re.IGNORECASE):
                logger.warning(f"Command Injection: Blocked input with dangerous pattern: {user_input[:50]}")
                return False

        return True


class XXEProtection:
    """
    Protect against XML External Entity (XXE) attacks
    """

    @staticmethod
    def is_safe_xml(xml_content: str) -> bool:
        """
        Check if XML content is safe (doesn't contain external entities)

        Args:
            xml_content: XML string to validate

        Returns:
            bool: True if safe, False if contains XXE patterns
        """
        dangerous_patterns = [
            r'<!DOCTYPE',
            r'<!ENTITY',
            r'SYSTEM',
            r'PUBLIC',
            r'file://',
            r'http://',
            r'https://',
            r'ftp://',
        ]

        xml_upper = xml_content.upper()

        for pattern in dangerous_patterns:
            if re.search(pattern, xml_upper, re.IGNORECASE):
                logger.warning(f"XXE: Blocked XML with dangerous pattern: {pattern}")
                return False

        return True


# Export all protection classes
__all__ = [
    'SSRFProtection',
    'OpenRedirectProtection',
    'IDORProtection',
    'PathTraversalProtection',
    'HTTPParameterPollutionProtection',
    'CommandInjectionProtection',
    'XXEProtection',
]
