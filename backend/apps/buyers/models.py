from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.core.validators import validate_gstin, validate_pan_number
from apps.farmers.models import VerificationStatus


class BuyerProfile(SoftDeleteModel):
    """Represents Individual, Retailer, Wholesaler, Distributor, or Restaurant buyers."""

    class BuyerCategory(models.TextChoices):
        INDIVIDUAL = 'INDIVIDUAL', 'Individual Buyer'
        RETAILER = 'RETAILER', 'Retailer'
        WHOLESALER = 'WHOLESALER', 'Wholesaler'
        DISTRIBUTOR = 'DISTRIBUTOR', 'Distributor'
        RESTAURANT = 'RESTAURANT', 'Restaurant / Food Business'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='buyer_profile',
    )
    buyer_category = models.CharField(
        max_length=20,
        choices=BuyerCategory.choices,
        default=BuyerCategory.INDIVIDUAL,
        db_index=True,
    )
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.APPROVED,
        db_index=True,
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_buyers',
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    procurement_preferences = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'f2m_buyer_profiles'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.full_name} ({self.buyer_category})'


class BusinessProfile(TimestampedModel):
    """B2B verification details for Retailers, Wholesalers, Distributors, and Restaurants."""

    buyer = models.OneToOneField(
        BuyerProfile,
        on_delete=models.CASCADE,
        related_name='business_profile',
    )
    business_name = models.CharField(max_length=200)
    gstin = models.CharField(max_length=15, blank=True, validators=[validate_gstin])
    pan_number = models.CharField(max_length=10, blank=True, validators=[validate_pan_number])
    fssai_license = models.CharField(max_length=50, blank=True)
    registration_number = models.CharField(max_length=80, blank=True)
    annual_procurement_inr = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    contact_person = models.CharField(max_length=150, blank=True)

    class Meta:
        db_table = 'f2m_business_profiles'


class BusinessAddress(TimestampedModel):
    """Delivery and billing addresses for buyers."""

    buyer = models.ForeignKey(BuyerProfile, on_delete=models.CASCADE, related_name='addresses')
    label = models.CharField(max_length=80, default='Primary')
    recipient_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=10)
    pincode = models.CharField(max_length=10)
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = 'f2m_business_addresses'
        ordering = ['-is_default', '-created_at']
