import uuid

from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.orders.models import Order


def generate_payment_ref() -> str:
    return f"PAY-{uuid.uuid4().hex[:12].upper()}"


def generate_refund_ref() -> str:
    return f"REF-{uuid.uuid4().hex[:10].upper()}"


class Payment(TimestampedModel):
    """Payment record for an order (never stores card numbers, CVV, or UPI PINs)."""

    class Method(models.TextChoices):
        UPI = 'UPI', 'UPI (Sandbox)'
        NET_BANKING = 'NET_BANKING', 'Net Banking (Sandbox)'
        CARD = 'CARD', 'Card (Tokenized Sandbox)'
        NEFT_RTGS = 'NEFT_RTGS', 'NEFT / RTGS Bank Transfer'

    class Status(models.TextChoices):
        INITIATED = 'INITIATED', 'Initiated'
        PENDING = 'PENDING', 'Pending Verification'
        SUCCESS = 'SUCCESS', 'Success'
        FAILED = 'FAILED', 'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='payments')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='payments')
    payment_reference = models.CharField(
        max_length=60, unique=True, default=generate_payment_ref
    )
    gateway_name = models.CharField(max_length=40, default='sandbox')
    gateway_order_id = models.CharField(max_length=100, blank=True, db_index=True)
    payment_method = models.CharField(max_length=20, choices=Method.choices, default=Method.UPI)
    amount_inr = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.INITIATED, db_index=True)
    is_mock = models.BooleanField(default=True, help_text='True for sandbox/simulated transactions')
    receipt_number = models.CharField(max_length=60, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    failure_reason = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_payments'
        ordering = ['-created_at']


class PaymentTransaction(TimestampedModel):
    """Idempotent ledger of gateway payment callbacks and verification events."""

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='transactions')
    idempotency_key = models.CharField(max_length=120, unique=True, db_index=True)
    gateway_txn_id = models.CharField(max_length=120, blank=True)
    event_type = models.CharField(max_length=50)  # INITIATED, CAPTURED, FAILED, REFUNDED
    amount_inr = models.DecimalField(max_digits=14, decimal_places=2)
    raw_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'f2m_payment_transactions'
        ordering = ['-created_at']


class Refund(TimestampedModel):
    class Status(models.TextChoices):
        REQUESTED = 'REQUESTED', 'Requested'
        APPROVED = 'APPROVED', 'Approved'
        PROCESSED = 'PROCESSED', 'Processed'
        REJECTED = 'REJECTED', 'Rejected'

    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, related_name='refunds')
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='refunds')
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='requested_refunds')
    processed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_refunds')
    amount_inr = models.DecimalField(max_digits=14, decimal_places=2)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED, db_index=True)
    refund_reference = models.CharField(max_length=60, unique=True, default=generate_refund_ref)
    decision_notes = models.TextField(blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'f2m_refunds'
        ordering = ['-created_at']
