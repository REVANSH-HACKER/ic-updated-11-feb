"""
Security utilities for authentication
"""
import requests
from django.conf import settings


def verify_recaptcha(request):
    """
    Verify Google reCAPTCHA response

    Args:
        request: Django HTTP request object

    Returns:
        bool: True if reCAPTCHA verification passes, False otherwise
    """
    recaptcha_response = request.POST.get('g-recaptcha-response')

    if not recaptcha_response:
        # No reCAPTCHA response provided
        return False

    try:
        # Verify with Google
        data = {
            'secret': settings.RECAPTCHA_PRIVATE_KEY,
            'response': recaptcha_response,
            'remoteip': get_client_ip(request)
        }

        response = requests.post(
            'https://www.google.com/recaptcha/api/siteverify',
            data=data,
            timeout=10
        )

        result = response.json()
        return result.get('success', False)

    except Exception:
        # If verification fails, return False
        return False


def get_client_ip(request):
    """
    Get client IP address from request
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
