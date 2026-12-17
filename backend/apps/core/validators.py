import os
import re
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError

INDIAN_PHONE_REGEX = re.compile(r'^(\+91)?[6-9]\d{9}$')
IFSC_REGEX = re.compile(r'^[A-Z]{4}0[A-Z0-9]{6}$')
PAN_REGEX = re.compile(r'^[A-Z]{5}[0-9]{4}[A-Z]$')
GSTIN_REGEX = re.compile(r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$')


def validate_indian_phone(value: str):
    cleaned = value.replace(' ', '').replace('-', '')
    if not INDIAN_PHONE_REGEX.match(cleaned):
        raise ValidationError('Enter a valid 10-digit Indian mobile number (optionally prefixed with +91).')


def validate_ifsc_code(value: str):
    if value and not IFSC_REGEX.match(value.upper()):
        raise ValidationError('Enter a valid 11-character Indian IFSC code (e.g., SBIN0001234).')


def validate_pan_number(value: str):
    if value and not PAN_REGEX.match(value.upper()):
        raise ValidationError('Enter a valid 10-character PAN number.')


def validate_gstin(value: str):
    if value and not GSTIN_REGEX.match(value.upper()):
        raise ValidationError('Enter a valid 15-character GSTIN.')


def validate_positive_decimal(value: Decimal):
    if value is not None and value <= Decimal(0):
        raise ValidationError('Value must be greater than zero.')


def validate_image_file(file_obj):
    if not file_obj:
        return
    ext = os.path.splitext(file_obj.name)[1].lower()
    if ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(f'Unsupported image format {ext}. Allowed: jpg, jpeg, png, webp.')
    if file_obj.size > settings.FILE_UPLOAD_MAX_MEMORY_SIZE:
        raise ValidationError('Image file size must not exceed 10 MB.')


def validate_document_file(file_obj):
    if not file_obj:
        return
    ext = os.path.splitext(file_obj.name)[1].lower()
    if ext not in settings.ALLOWED_DOCUMENT_EXTENSIONS:
        raise ValidationError(f'Unsupported document format {ext}. Allowed: pdf, jpg, jpeg, png.')
    if file_obj.size > settings.FILE_UPLOAD_MAX_MEMORY_SIZE:
        raise ValidationError('Document file size must not exceed 10 MB.')
