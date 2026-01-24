"""
Email Validation Utilities
===========================

Validates emails and detects temporary/disposable email addresses.
"""

from django.core.exceptions import ValidationError
from django.core.validators import validate_email as django_validate_email
import re

# Comprehensive list of temporary/disposable email domains
TEMP_EMAIL_DOMAINS = {
    # Popular temporary email services
    '10minutemail.com', '10minutemail.net', 'guerrillamail.com', 'guerrillamail.net',
    'guerrillamailblock.com', 'sharklasers.com', 'spam4.me', 'grr.la',
    'mailinator.com', 'mailinator2.com', 'sogetthis.com', 'mailin8r.com',
    'tempmail.com', 'temp-mail.org', 'throwaway.email', 'getnada.com',
    'fakeinbox.com', 'yopmail.com', 'yopmail.fr', 'cool.fr.nf',
    'jetable.fr.nf', 'nospam.ze.tc', 'nomail.xl.cx', 'mega.zik.dj',
    '速达.com', 'trashmail.com', 'trashmail.net', 'klzlk.com',
    'maildrop.cc', 'mailnesia.com', 'emailondeck.com', 'mintemail.com',
    'mytemp.email', 'tempinbox.com', 'dispostable.com', 'throwawaymail.com',
    'mohmal.com', 'emailfake.com', 'getairmail.com', 'tempr.email',
    'gmailnator.com', 'tempmailaddress.com', '20minutemail.com', '33mail.com',
    'anonbox.net', 'armyspy.com', 'binkmail.com', 'bobmail.info',
    'deadaddress.com', 'dodgeit.com', 'e4ward.com', 'emltmp.com',
    'filzmail.com', 'gishpuppy.com', 'hidemail.de', 'incognitomail.org',
    'jetable.org', 'kurzepost.de', 'mailcatch.com', 'maileater.com',
    'mailexpire.com', 'mailfreeonline.com', 'mailmetrash.com', 'mailmoat.com',
    'mailnull.com', 'meltmail.com', 'mintemail.com', 'mytrashmail.com',
    'netmails.net', 'neverbox.com', 'no-spam.ws', 'noclickemail.com',
    'despam.it', 'spambox.us', 'spamgourmet.com', 'spamhole.com',
    'spaml.de', 'tempemail.net', 'tempinbox.co.uk', 'tempmailer.com',
    'tempomail.fr', 'temporaryemail.net', 'thankyou2010.com', 'trash-mail.com',
    'trash2009.com', 'trashdevil.com', 'trashemail.de', 'trashymail.com',
    'tyldd.com', 'wegwerfmail.de', 'wegwerfmail.net', 'wegwerfmail.org',
    'wh4f.org', 'whatpaas.com', 'yopmail.com', 'zoemail.org',

    # Additional common ones
    'mailsac.com', 'disposablemail.com', 'temp.email', 'tmpmail.net',
    'harakirimail.com', 'spamgourmet.org', 'mailcatch.com', 'maildrop.cc',
    'inboxkitten.com', 'burnermail.io', 'getnada.cc', 'guerrillamail.org',
    'moakt.com', 'rootfest.net', 'anonymbox.com', 'mailforspam.com',
}


def is_temporary_email(email):
    """
    Check if email is from a temporary/disposable email service

    Args:
        email: Email address to check

    Returns:
        bool: True if temporary email, False otherwise
    """
    if not email:
        return False

    try:
        # Extract domain from email
        domain = email.lower().split('@')[-1].strip()

        # Check against known temporary domains
        return domain in TEMP_EMAIL_DOMAINS
    except Exception:
        return False


def validate_email_format(email):
    """
    Validate email format using Django's built-in validator

    Args:
        email: Email address to validate

    Raises:
        ValidationError: If email format is invalid
    """
    try:
        django_validate_email(email)
    except ValidationError:
        raise ValidationError('Please enter a valid email address.')


def validate_email_not_temporary(email):
    """
    Validate that email is not from a temporary/disposable service

    Args:
        email: Email address to validate

    Raises:
        ValidationError: If email is temporary/disposable
    """
    if is_temporary_email(email):
        raise ValidationError(
            'Temporary or disposable email addresses are not allowed. '
            'Please use a permanent email address.'
        )


def validate_email_comprehensive(email):
    """
    Comprehensive email validation
    - Checks format
    - Checks if temporary/disposable

    Args:
        email: Email address to validate

    Raises:
        ValidationError: If validation fails

    Returns:
        str: Cleaned email address (lowercase, stripped)
    """
    # Clean email
    email = email.strip().lower()

    # Validate format
    validate_email_format(email)

    # Validate not temporary
    validate_email_not_temporary(email)

    return email


# Email validators for forms
email_validators = [
    validate_email_format,
    validate_email_not_temporary,
]
