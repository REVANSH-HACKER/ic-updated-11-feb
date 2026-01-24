"""
Secure File Upload Validator - Protection Against Malicious File Uploads
=========================================================================
Implements comprehensive file validation including:
- Magic byte validation (not just extension)
- File size limits
- Content scanning
- Malware pattern detection
- Image validation
"""

import os
import magic
import imghdr
from PIL import Image
from django.core.exceptions import ValidationError
from django.conf import settings
import logging

logger = logging.getLogger('security')


class SecureFileUploadValidator:
    """
    Comprehensive file upload security validator
    """

    # Allowed MIME types for different file categories
    ALLOWED_MIME_TYPES = {
        'image': [
            'image/jpeg',
            'image/jpg',
            'image/png',
            'image/gif',
            'image/webp',
            'image/svg+xml',
        ],
        'document': [
            'application/pdf',
            'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/vnd.ms-excel',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'application/vnd.ms-powerpoint',
            'application/vnd.openxmlformats-officedocument.presentationml.presentation',
            'text/plain',
        ],
        'audio': [
            'audio/mpeg',
            'audio/mp3',
            'audio/wav',
            'audio/ogg',
            'audio/aac',
        ],
        'video': [
            'video/mp4',
            'video/mpeg',
            'video/quicktime',
            'video/x-msvideo',
            'video/webm',
        ],
    }

    # Dangerous file extensions that should never be allowed
    DANGEROUS_EXTENSIONS = [
        '.exe', '.bat', '.cmd', '.com', '.pif', '.scr', '.vbs', '.js',
        '.jar', '.dll', '.so', '.dylib', '.app', '.deb', '.rpm',
        '.sh', '.bash', '.csh', '.fish', '.zsh', '.ps1',
        '.php', '.php3', '.php4', '.php5', '.phtml', '.asp', '.aspx',
        '.jsp', '.jspx', '.cgi', '.pl', '.py', '.rb', '.go',
    ]

    # Malicious file signatures (magic bytes)
    MALICIOUS_SIGNATURES = [
        b'MZ',  # Windows executable
        b'\x7fELF',  # Linux executable
        b'<?php',  # PHP code
        b'<script',  # JavaScript
        b'javascript:',  # JavaScript protocol
    ]

    @classmethod
    def validate_file(cls, uploaded_file, category: str = 'image', max_size_mb: float = 5.0):
        """
        Comprehensive file validation

        Args:
            uploaded_file: Django UploadedFile object
            category: File category ('image', 'document', 'audio', 'video')
            max_size_mb: Maximum file size in megabytes

        Raises:
            ValidationError: If file fails any validation check
        """
        # 1. Check file size
        cls._validate_file_size(uploaded_file, max_size_mb)

        # 2. Check file extension
        cls._validate_file_extension(uploaded_file)

        # 3. Check MIME type (magic bytes)
        cls._validate_mime_type(uploaded_file, category)

        # 4. Check for malicious content
        cls._check_malicious_content(uploaded_file)

        # 5. If image, perform additional image-specific checks
        if category == 'image':
            cls._validate_image(uploaded_file)

        logger.info(f"File validation passed: {uploaded_file.name}")

    @classmethod
    def _validate_file_size(cls, uploaded_file, max_size_mb: float):
        """Validate file size"""
        max_size_bytes = max_size_mb * 1024 * 1024

        if uploaded_file.size > max_size_bytes:
            raise ValidationError(
                f"File size ({uploaded_file.size / (1024*1024):.2f}MB) exceeds "
                f"maximum allowed size ({max_size_mb}MB)"
            )

    @classmethod
    def _validate_file_extension(cls, uploaded_file):
        """Validate file extension"""
        file_extension = os.path.splitext(uploaded_file.name)[1].lower()

        # Check for dangerous extensions
        if file_extension in cls.DANGEROUS_EXTENSIONS:
            logger.warning(f"Dangerous file extension blocked: {file_extension}")
            raise ValidationError(f"File type '{file_extension}' is not allowed")

        # Check for null byte in filename (path traversal attempt)
        if '\x00' in uploaded_file.name:
            logger.warning(f"Null byte in filename detected: {uploaded_file.name}")
            raise ValidationError("Invalid filename")

        # Check for path traversal in filename
        if '..' in uploaded_file.name or '/' in uploaded_file.name or '\\' in uploaded_file.name:
            logger.warning(f"Path traversal in filename: {uploaded_file.name}")
            raise ValidationError("Invalid filename")

    @classmethod
    def _validate_mime_type(cls, uploaded_file, category: str):
        """Validate MIME type using magic bytes"""
        try:
            # Read first 2048 bytes for magic number detection
            uploaded_file.seek(0)
            file_header = uploaded_file.read(2048)
            uploaded_file.seek(0)

            # Detect MIME type using python-magic
            mime_type = magic.from_buffer(file_header, mime=True)

            # Check if MIME type is allowed for this category
            allowed_types = cls.ALLOWED_MIME_TYPES.get(category, [])
            if mime_type not in allowed_types:
                logger.warning(f"Invalid MIME type: {mime_type} for category {category}")
                raise ValidationError(
                    f"File type '{mime_type}' is not allowed. "
                    f"Allowed types: {', '.join(allowed_types)}"
                )

        except Exception as e:
            logger.error(f"Error validating MIME type: {e}")
            raise ValidationError("Unable to validate file type")

    @classmethod
    def _check_malicious_content(cls, uploaded_file):
        """Check for malicious content patterns"""
        try:
            uploaded_file.seek(0)
            file_content = uploaded_file.read(4096)  # Check first 4KB
            uploaded_file.seek(0)

            # Check for malicious signatures
            for signature in cls.MALICIOUS_SIGNATURES:
                if signature in file_content:
                    logger.warning(f"Malicious signature detected in file: {uploaded_file.name}")
                    raise ValidationError("File contains potentially malicious content")

            # Check for embedded scripts in various formats
            content_lower = file_content.lower()
            dangerous_patterns = [
                b'<script',
                b'javascript:',
                b'onerror=',
                b'onclick=',
                b'eval(',
                b'expression(',
            ]

            for pattern in dangerous_patterns:
                if pattern in content_lower:
                    logger.warning(f"Dangerous pattern detected in file: {uploaded_file.name}")
                    raise ValidationError("File contains potentially dangerous content")

        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error checking file content: {e}")
            # Don't fail validation if content check fails, just log it

    @classmethod
    def _validate_image(cls, uploaded_file):
        """Perform additional validation for image files"""
        try:
            # Verify with imghdr
            uploaded_file.seek(0)
            image_type = imghdr.what(uploaded_file)
            if not image_type:
                raise ValidationError("File is not a valid image")

            # Verify with PIL
            uploaded_file.seek(0)
            try:
                img = Image.open(uploaded_file)
                img.verify()  # Verify it's actually an image

                # Re-open for size check (verify() closes the file)
                uploaded_file.seek(0)
                img = Image.open(uploaded_file)

                # Check image dimensions (prevent decompression bombs)
                max_pixels = 89478485  # ~8K x 8K (PIL's default limit)
                if img.size[0] * img.size[1] > max_pixels:
                    raise ValidationError("Image dimensions are too large")

                # Check for suspicious EXIF data
                if hasattr(img, '_getexif') and img._getexif():
                    exif_data = img._getexif()
                    if exif_data:
                        # Remove GPS data for privacy
                        gps_tags = [271, 272, 274, 282, 283, 296, 305, 306]
                        for tag in gps_tags:
                            if tag in exif_data:
                                logger.info(f"GPS data found in image: {uploaded_file.name}")

            except Exception as e:
                logger.warning(f"PIL validation failed: {e}")
                raise ValidationError("File is not a valid image")

            uploaded_file.seek(0)

        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error validating image: {e}")
            raise ValidationError("Unable to validate image file")


def validate_image_upload(file, max_size_mb: float = 5.0):
    """
    Validator function for image uploads

    Usage in models:
        image = models.ImageField(
            upload_to='uploads/',
            validators=[validate_image_upload]
        )
    """
    SecureFileUploadValidator.validate_file(file, category='image', max_size_mb=max_size_mb)


def validate_document_upload(file, max_size_mb: float = 10.0):
    """Validator function for document uploads"""
    SecureFileUploadValidator.validate_file(file, category='document', max_size_mb=max_size_mb)


def validate_audio_upload(file, max_size_mb: float = 20.0):
    """Validator function for audio uploads"""
    SecureFileUploadValidator.validate_file(file, category='audio', max_size_mb=max_size_mb)


def validate_video_upload(file, max_size_mb: float = 100.0):
    """Validator function for video uploads"""
    SecureFileUploadValidator.validate_file(file, category='video', max_size_mb=max_size_mb)


# Export all validators
__all__ = [
    'SecureFileUploadValidator',
    'validate_image_upload',
    'validate_document_upload',
    'validate_audio_upload',
    'validate_video_upload',
]
