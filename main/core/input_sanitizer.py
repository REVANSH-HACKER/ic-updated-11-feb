"""
Production-Grade Input Sanitization for India Chamber
Prevents XSS, SQL Injection, and other injection attacks
"""

import re
import html
import bleach
from django.utils.html import escape, strip_tags


class InputSanitizer:
    """
    Comprehensive input sanitization utility
    """

    # Allowed HTML tags for rich text (CKEditor content)
    ALLOWED_TAGS = [
        'p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'ul', 'ol', 'li', 'a', 'img', 'blockquote', 'code', 'pre',
        'table', 'thead', 'tbody', 'tr', 'th', 'td'
    ]

    # Allowed HTML attributes
    ALLOWED_ATTRIBUTES = {
        'a': ['href', 'title', 'target'],
        'img': ['src', 'alt', 'title', 'width', 'height'],
        'table': ['class'],
        'td': ['colspan', 'rowspan'],
        'th': ['colspan', 'rowspan'],
    }

    @staticmethod
    def sanitize_text(text):
        """
        Sanitize plain text input (names, titles, etc.)
        Removes all HTML and dangerous characters
        """
        if not text or not isinstance(text, str):
            return text

        # Remove HTML tags
        text = strip_tags(text)

        # Escape HTML entities
        text = escape(text)

        # Remove null bytes
        text = text.replace('\x00', '')

        # Normalize whitespace
        text = ' '.join(text.split())

        return text.strip()

    @staticmethod
    def sanitize_email(email):
        """
        Sanitize and validate email address
        """
        if not email or not isinstance(email, str):
            return email

        # Convert to lowercase and strip whitespace
        email = email.lower().strip()

        # Basic email regex validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return None

        # Remove any HTML
        email = strip_tags(email)

        return email

    @staticmethod
    def sanitize_phone(phone):
        """
        Sanitize phone number - keep only digits, +, -, (, )
        """
        if not phone or not isinstance(phone, str):
            return phone

        # Remove HTML
        phone = strip_tags(phone)

        # Keep only allowed characters
        phone = re.sub(r'[^0-9+\-() ]', '', phone)

        return phone.strip()

    @staticmethod
    def sanitize_url(url):
        """
        Sanitize URL - prevent javascript:, data:, etc.
        """
        if not url or not isinstance(url, str):
            return url

        # Remove HTML
        url = strip_tags(url)

        # Remove whitespace
        url = url.strip()

        # Block dangerous protocols
        dangerous_protocols = ['javascript:', 'data:', 'vbscript:', 'file:']
        url_lower = url.lower()

        for protocol in dangerous_protocols:
            if url_lower.startswith(protocol):
                return None

        # Only allow http, https, mailto, tel
        allowed_protocols = ['http://', 'https://', 'mailto:', 'tel:', '//']
        has_protocol = any(url_lower.startswith(p) for p in allowed_protocols)

        # If no protocol and doesn't start with /, add https://
        if not has_protocol and not url.startswith('/'):
            url = 'https://' + url

        return url

    @staticmethod
    def sanitize_html(html_content):
        """
        Sanitize HTML content (for CKEditor fields)
        Removes dangerous tags and attributes while preserving safe formatting
        """
        if not html_content or not isinstance(html_content, str):
            return html_content

        # Use bleach to clean HTML
        clean_html = bleach.clean(
            html_content,
            tags=InputSanitizer.ALLOWED_TAGS,
            attributes=InputSanitizer.ALLOWED_ATTRIBUTES,
            strip=True
        )

        return clean_html

    @staticmethod
    def sanitize_filename(filename):
        """
        Sanitize file upload names
        """
        if not filename or not isinstance(filename, str):
            return filename

        # Remove path separators
        filename = filename.replace('/', '').replace('\\', '')

        # Remove dangerous characters
        filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)

        # Prevent double extensions (.php.jpg)
        parts = filename.rsplit('.', 1)
        if len(parts) == 2:
            name, ext = parts
            name = name.replace('.', '_')
            filename = f"{name}.{ext}"

        return filename[:255]  # Limit length

    @staticmethod
    def sanitize_number(number):
        """
        Sanitize numeric input
        """
        if not number:
            return number

        if isinstance(number, (int, float)):
            return number

        if isinstance(number, str):
            # Remove all non-numeric characters except . and -
            number = re.sub(r'[^0-9.\-]', '', number)

            try:
                # Try to convert to int
                if '.' not in number:
                    return int(number)
                else:
                    return float(number)
            except (ValueError, TypeError):
                return None

        return None


def sanitize_form_data(form_data):
    """
    Sanitize all form data before saving
    Usage:
        cleaned_data = sanitize_form_data(request.POST)
    """
    sanitized = {}

    for key, value in form_data.items():
        if isinstance(value, str):
            # Sanitize based on field name
            if 'email' in key.lower():
                sanitized[key] = InputSanitizer.sanitize_email(value)
            elif 'phone' in key.lower() or 'mobile' in key.lower():
                sanitized[key] = InputSanitizer.sanitize_phone(value)
            elif 'url' in key.lower() or 'website' in key.lower() or 'linkedin' in key.lower():
                sanitized[key] = InputSanitizer.sanitize_url(value)
            elif 'description' in key.lower() or 'message' in key.lower() or 'content' in key.lower():
                # HTML fields - allow some formatting
                sanitized[key] = InputSanitizer.sanitize_html(value)
            else:
                # Plain text fields
                sanitized[key] = InputSanitizer.sanitize_text(value)
        else:
            # Non-string values pass through
            sanitized[key] = value

    return sanitized
