import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.farmers.models import FarmerProfile
from apps.orders.models import Order


def generate_settlement_ref() -> str:
    return f"STL-{uuid.uuid4().hex[:10].upper()}"


class CommissionConfig(TimestampedModel):
    """Configurable platform commission rate."""

    name = models.CharField(max_length=100, unique=True)
    rate_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('3.50'))
    is_active = models.BooleanField(default=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        db_table = 'f2m_commissions'


class Settlement(TimestampedModel):
    """Payable amount owed to a farmer for a completed order after commission and deductions."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending Review'
        APPROVED = 'APPROVED', 'Approved'
        SETTLED = 'SETTLED', 'Settled / Paid'
        ON_HOLD = 'ON_HOLD', 'On Hold'

    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='settlements')
    farmer = models.ForeignKey(FarmerProfile, on_delete=models.PROTECT, related_name='settlements')
    settlement_reference = models.CharField(
        max_length=60, unique=True, default=generate_settlement_ref
    )
    gross_amount_inr = models.DecimalField(max_digits=14, decimal_places=2)
    commission_amount_inr = models.DecimalField(max_digits=12, decimal_places=2)
    deductions_inr = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    net_payable_inr = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    payout_utr = models.CharField(max_length=80, blank=True)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_settlements'
    )
    settled_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_settlements'
        unique_together = ('order', 'farmer')
        ordering = ['-created_at']


class FinancialReconciliation(TimestampedModel):
    """Finance manager reconciliation summary for a date range."""

    period_start = models.DateField()
    period_end = models.DateField()
    total_gross_payments_inr = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    total_refunds_inr = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    total_commissions_inr = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    total_settlements_inr = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    discrepancy_inr = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    status = models.CharField(max_length=20, default='RECONCILED')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_financial_reconciliations'
        ordering = ['-created_at']
