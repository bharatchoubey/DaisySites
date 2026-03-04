"""
File upload validators for DaisySites.
Prevents malicious file uploads and DoS attacks.
"""
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator


# Maximum file size: 5MB (5 * 1024 * 1024 bytes)
MAX_IMAGE_SIZE = 5 * 1024 * 1024

# Allowed image extensions
ALLOWED_IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'webp', 'gif']


def validate_image_size(value):
    """
    Validate that uploaded image file size does not exceed MAX_IMAGE_SIZE.
    
    Prevents DoS attacks via large file uploads and storage exhaustion.
    """
    if value.size > MAX_IMAGE_SIZE:
        raise ValidationError(
            f'Image file too large. Maximum size is {MAX_IMAGE_SIZE / (1024 * 1024):.1f}MB.'
        )


def validate_image_file(value):
    """
    Combined validator for image files: checks both extension and size.
    
    Usage in models:
        image = models.ImageField(
            upload_to='products/',
            validators=[validate_image_file]
        )
    """
    # Validate file extension
    extension_validator = FileExtensionValidator(allowed_extensions=ALLOWED_IMAGE_EXTENSIONS)
    extension_validator(value)
    
    # Validate file size
    validate_image_size(value)
