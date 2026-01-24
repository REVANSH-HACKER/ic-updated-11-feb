"""
Exception Handling Decorator
=============================

Centralized exception handling for all views and forms.
"""

from functools import wraps
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib import messages
from django.db import OperationalError, IntegrityError
import logging
import traceback

logger = logging.getLogger(__name__)


def handle_view_exceptions(view_func):
    """
    Decorator to handle exceptions in views

    Catches all exceptions and returns appropriate error responses
    - For POST requests: Returns JSON error or renders form with error message
    - For GET requests: Renders error page with user-friendly message
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        try:
            return view_func(request, *args, **kwargs)

        except IntegrityError as e:
            # Database integrity error (duplicate entry, constraint violation)
            logger.error(f"IntegrityError in {view_func.__name__}: {str(e)}")
            logger.error(traceback.format_exc())

            error_message = "This information already exists in our system. Please check your input."

            if 'email' in str(e).lower() or 'unique' in str(e).lower():
                error_message = "An account with this email already exists. Please login or use a different email."

            if request.method == 'POST':
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': error_message}, status=400)
                messages.error(request, error_message)
                return view_func(request, *args, **kwargs)

            return render(request, 'errors/500.html', {
                'error_message': error_message,
                'error_code': 'INTEGRITY_ERROR'
            }, status=500)

        except OperationalError as e:
            # Database connection error
            logger.error(f"OperationalError in {view_func.__name__}: {str(e)}")
            logger.error(traceback.format_exc())

            error_message = "We're experiencing technical difficulties. Please try again in a few moments."

            if request.method == 'POST':
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': error_message}, status=503)
                messages.error(request, error_message)
                return view_func(request, *args, **kwargs)

            return render(request, 'errors/500.html', {
                'error_message': error_message,
                'error_code': 'DATABASE_ERROR'
            }, status=503)

        except ValueError as e:
            # Invalid value/data error
            logger.error(f"ValueError in {view_func.__name__}: {str(e)}")
            logger.error(traceback.format_exc())

            error_message = "Invalid data provided. Please check your input and try again."

            if request.method == 'POST':
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': error_message}, status=400)
                messages.error(request, error_message)
                return view_func(request, *args, **kwargs)

            return render(request, 'errors/400.html', {
                'error_message': error_message,
                'error_code': 'INVALID_DATA'
            }, status=400)

        except PermissionError as e:
            # Permission denied error
            logger.error(f"PermissionError in {view_func.__name__}: {str(e)}")
            logger.error(traceback.format_exc())

            error_message = "You don't have permission to perform this action."

            if request.method == 'POST':
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': error_message}, status=403)
                messages.error(request, error_message)
                return view_func(request, *args, **kwargs)

            return render(request, 'errors/403.html', {
                'error_message': error_message,
                'error_code': 'PERMISSION_DENIED'
            }, status=403)

        except Exception as e:
            # Catch-all for any other unexpected errors
            logger.error(f"Unexpected error in {view_func.__name__}: {str(e)}")
            logger.error(traceback.format_exc())

            error_message = "An unexpected error occurred. Our team has been notified and is working on it."

            if request.method == 'POST':
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': error_message}, status=500)
                messages.error(request, error_message)
                try:
                    return view_func(request, *args, **kwargs)
                except:
                    pass

            return render(request, 'errors/500.html', {
                'error_message': error_message,
                'error_code': 'UNEXPECTED_ERROR',
                'error_detail': str(e) if request.user.is_staff else None
            }, status=500)

    return wrapper


def handle_form_errors(form, request=None):
    """
    Helper function to format form errors into user-friendly messages

    Args:
        form: Django form with errors
        request: HTTP request object (optional, for adding messages)

    Returns:
        list: List of error messages
    """
    error_messages = []

    for field, errors in form.errors.items():
        if field == '__all__':
            for error in errors:
                error_messages.append(error)
        else:
            field_name = form.fields[field].label if field in form.fields else field
            for error in errors:
                error_messages.append(f"{field_name}: {error}")

    # Add messages to request if provided
    if request:
        for error in error_messages:
            messages.error(request, error)

    return error_messages


def log_form_submission(view_name, request, form_data=None, success=True):
    """
    Log form submissions for monitoring and debugging

    Args:
        view_name: Name of the view/form
        request: HTTP request object
        form_data: Dictionary of form data (sensitive data will be masked)
        success: Whether submission was successful
    """
    # Mask sensitive fields
    sensitive_fields = ['password', 'confirm_password', 'otp', 'token']
    safe_data = {}

    if form_data:
        for key, value in form_data.items():
            if key.lower() in sensitive_fields:
                safe_data[key] = '***MASKED***'
            else:
                safe_data[key] = value

    log_message = f"{view_name} - {'SUCCESS' if success else 'FAILED'} - IP: {request.META.get('REMOTE_ADDR')} - Data: {safe_data}"

    if success:
        logger.info(log_message)
    else:
        logger.warning(log_message)
