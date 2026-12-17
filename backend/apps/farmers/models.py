from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.core.validators import (
    validate_document_file,
    validate_ifsc_code,
    validate_pan_number,
)


class VerificationStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending Review'
    UNDER_REVIEW = 'UNDER_REVIEW', 'Under Review'
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'


class FarmerProfile(SoftDeleteModel):
    """Represents a registered farmer with bank settlement and verification status."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='farmer_profile',
    )
    farm_display_name = models.CharField(max_length=150)
    bio = models.TextField(blank=True)
    experience_years = models.PositiveSmallIntegerField(default=0)
    aadhaar_last4 = models.CharField(max_length=4, blank=True)
    pan_number = models.CharField(max_length=10, blank=True, validators=[validate_pan_number])
    bank_account_holder = models.CharField(max_length=150, blank=True)
    bank_account_number = models.CharField(max_length=30, blank=True)
    bank_ifsc = models.CharField(max_length=11, blank=True, validators=[validate_ifsc_code])
    bank_name = models.CharField(max_length=100, blank=True)
    upi_id = models.CharField(max_length=100, blank=True)

    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_index=True,
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_farmers',
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    rating_avg = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal('0.00'))
    total_reviews = models.PositiveIntegerField(default=0)
    reputation_score = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('100.00'))

    class Meta:
        db_table = 'f2m_farmer_profiles'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.farm_display_name} ({self.user.email})'

    @property
    def is_verified(self) -> bool:
        return self.verification_status == VerificationStatus.APPROVED


class FarmerDocument(TimestampedModel):
    """Agricultural and KYC documents submitted by farmers for verification."""

    class DocumentType(models.TextChoices):
        LAND_RECORD = 'LAND_RECORD', 'Land Record (7/12 / Patta / Khatauni)'
        AADHAAR = 'AADHAAR', 'Aadhaar Card'
        PAN = 'PAN', 'PAN Card'
        BANK_PASSBOOK = 'BANK_PASSBOOK', 'Bank Passbook / Cancelled Cheque'
        ORGANIC_CERT = 'ORGANIC_CERT', 'Organic / NPOP Certificate'
        OTHER = 'OTHER', 'Other Agricultural Document'

    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=30, choices=DocumentType.choices)
    document_number = models.CharField(max_length=80, blank=True)
    file = models.FileField(
        upload_to='farmer_documents/',
        null=True,
        blank=True,
        validators=[validate_document_file],
    )
    document_url = models.URLField(blank=True)
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
    )
    reviewer_notes = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_farmer_documents'
        ordering = ['-created_at']
