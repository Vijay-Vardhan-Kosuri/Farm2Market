import uuid

from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.orders.models import Order


def generate_dispute_number() -> str:
    return f"DSP-{uuid.uuid4().hex[:8].upper()}"


class Dispute(TimestampedModel):
    class DisputeType(models.TextChoices):
        DAMAGED_PRODUCE = 'DAMAGED_PRODUCE', 'Damaged Produce'
        WRONG_QUANTITY = 'WRONG_QUANTITY', 'Incorrect Quantity'
        POOR_QUALITY = 'POOR_QUALITY', 'Quality Mismatch'
        PAYMENT_ISSUE = 'PAYMENT_ISSUE', 'Payment Issue'
        DELIVERY_ISSUE = 'DELIVERY_ISSUE', 'Delivery Failure / Delay'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        UNDER_REVIEW = 'UNDER_REVIEW', 'Under Review'
        ESCALATED = 'ESCALATED', 'Escalated'
        RESOLVED_REFUND = 'RESOLVED_REFUND', 'Resolved with Refund'
        RESOLVED_REJECTED = 'RESOLVED_REJECTED', 'Rejected / Closed'

    dispute_number = models.CharField(
        max_length=30, unique=True, default=generate_dispute_number
    )
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='disputes')
    raised_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='raised_disputes')
    dispute_type = models.CharField(max_length=30, choices=DisputeType.choices)
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.OPEN, db_index=True)
    description = models.TextField()
    evidence_url = models.URLField(blank=True)
    claimed_refund_inr = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_disputes'
    )
    resolution_notes = models.TextField(blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'f2m_disputes'
        ordering = ['-created_at']
