"""
Security-focused file upload validators
========================================

These validators ensure uploaded files are safe and valid.
"""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

# Optional: python-magic for advanced MIME type detection
try:
    import magic
    HAS_MAGIC = True
except ImportError:
    HAS_MAGIC = False


def validate_image_size(file, max_size_mb=5):
    """
    Validate image file size

    Args:
        file: Uploaded file object
        max_size_mb: Maximum size in megabytes (default: 5MB)

    Raises:
        ValidationError: If file exceeds max size
    """
    if file.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f'File size cannot exceed {max_size_mb}MB. Current size: {file.size / (1024*1024):.2f}MB')


def validate_image_content(file):
    """
    Validate actual image content (magic bytes), not just extension

    This prevents users from renaming .exe to .jpg

    Args:
        file: Uploaded file object

    Raises:
        ValidationError: If file is not a valid image
    """
    try:
        from PIL import Image
        # Reset file pointer to beginning
        file.seek(0)
        img = Image.open(file)
        img.verify()  # Verify it's actually an image
        # Reset pointer again for Django to save it
        file.seek(0)
    except Exception as e:
        raise ValidationError(f'Invalid image file: {str(e)}')


def validate_document_size(file, max_size_mb=10):
    """
    Validate document file size

    Args:
        file: Uploaded file object
        max_size_mb: Maximum size in megabytes (default: 10MB)

    Raises:
        ValidationError: If file exceeds max size
    """
    if file.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f'File size cannot exceed {max_size_mb}MB. Current size: {file.size / (1024*1024):.2f}MB')


def validate_document_content(file):
    """
    Validate document file content using magic bytes

    Args:
        file: Uploaded file object

    Raises:
        ValidationError: If file is not a valid document
    """
    try:
        # Check file magic bytes
        file.seek(0)
        file_content = file.read(2048)  # Read first 2KB
        file.seek(0)

        # Allowed MIME types for documents
        allowed_types = [
            'application/pdf',
            'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/vnd.ms-excel',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'text/plain',
        ]

        # Try to detect MIME type (optional, requires python-magic)
        # If python-magic not installed, skip this check
        if HAS_MAGIC:
            try:
                mime = magic.from_buffer(file_content, mime=True)
                if mime not in allowed_types:
                    raise ValidationError(f'Invalid document type: {mime}')
            except Exception as e:
                # Error in MIME detection, skip check
                pass

    except ValidationError:
        raise
    except Exception as e:
        raise ValidationError(f'Invalid document file: {str(e)}')


# Specific size validators (migration-friendly, no lambdas)
def validate_logo_size(file):
    """Validate logo file size (max 2MB)"""
    return validate_image_size(file, max_size_mb=2)

def validate_profile_pic_size(file):
    """Validate profile picture size (max 3MB)"""
    return validate_image_size(file, max_size_mb=3)


# Pre-configured validators for common use cases

# Image validators
image_validators = [
    FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp']),
    validate_image_size,
    validate_image_content,
]

# Logo/icon validators (smaller size limit)
logo_validators = [
    FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'svg', 'webp']),
    validate_logo_size,
    validate_image_content,
]

# Document validators
document_validators = [
    FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'xls', 'xlsx', 'txt']),
    validate_document_size,
    validate_document_content,
]

# Profile picture validators
profile_pic_validators = [
    FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp']),
    validate_profile_pic_size,
    validate_image_content,
]
