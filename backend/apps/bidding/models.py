from django.conf import settings
from django.db import models

from apps.core.constants import MEASUREMENT_UNITS
from apps.core.models import TimestampedModel
from apps.core.validators import validate_positive_decimal
from apps.products.models import Category, Product


class Bid(TimestampedModel):
    """Buyer-initiated direct bid and farmer counter-offer negotiation."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending Farmer Review'
        COUNTERED = 'COUNTERED', 'Counter-Offer Sent'
        ACCEPTED = 'ACCEPTED', 'Accepted'
        REJECTED = 'REJECTED', 'Rejected'
        EXPIRED = 'EXPIRED', 'Expired'
        CONVERTED = 'CONVERTED', 'Converted to Order'

    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submitted_bids'
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='bids')
    requested_quantity = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[validate_positive_decimal]
    )
    proposed_price_inr = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[validate_positive_decimal]
    )
    counter_price_inr = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    agreed_price_inr = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    buyer_notes = models.TextField(blank=True)
    farmer_notes = models.TextField(blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'f2m_bids'
        ordering = ['-created_at']


class BidHistory(TimestampedModel):
    """Immutable negotiation timeline for a bid."""

    bid = models.ForeignKey(Bid, on_delete=models.CASCADE, related_name='history')
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=40)
    price_per_unit_inr = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    message = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_bid_history'
        ordering = ['created_at']


class ProcurementRequest(TimestampedModel):
    """Bulk or recurring procurement request posted by Retailers, Wholesalers, or Restaurants."""

    class Frequency(models.TextChoices):
        ONCE = 'ONCE', 'One-time'
        WEEKLY = 'WEEKLY', 'Weekly'
        BIWEEKLY = 'BIWEEKLY', 'Bi-weekly'
        MONTHLY = 'MONTHLY', 'Monthly'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        IN_NEGOTIATION = 'IN_NEGOTIATION', 'In Negotiation'
        FULFILLED = 'FULFILLED', 'Fulfilled'
        CANCELLED = 'CANCELLED', 'Cancelled'

    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='procurement_requests'
    )
    title = models.CharField(max_length=180)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    required_quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit = models.CharField(max_length=20, choices=MEASUREMENT_UNITS, default='quintal')
    target_price_inr = models.DecimalField(max_digits=12, decimal_places=2)
    delivery_state = models.CharField(max_length=10)
    delivery_district = models.CharField(max_length=100)
    delivery_by_date = models.DateField(null=True, blank=True)
    frequency = models.CharField(max_length=20, choices=Frequency.choices, default=Frequency.ONCE)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN, db_index=True)
    specifications = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_procurement_requests'
        ordering = ['-created_at']
