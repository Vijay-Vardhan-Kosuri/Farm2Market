import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.constants import MEASUREMENT_UNITS
from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.farmers.models import FarmerProfile
from apps.products.models import Product


def generate_order_number() -> str:
    return f"F2M-{uuid.uuid4().hex[:10].upper()}"


def generate_invoice_number() -> str:
    return f"INV-{uuid.uuid4().hex[:10].upper()}"


class Order(SoftDeleteModel):
    """Core purchase order supporting cart checkout, accepted bids, and auction wins."""

    class Status(models.TextChoices):
        PENDING_PAYMENT = 'PENDING_PAYMENT', 'Pending Payment'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        PACKING = 'PACKING', 'Packing in Progress'
        READY_FOR_PICKUP = 'READY_FOR_PICKUP', 'Ready for Pickup'
        IN_TRANSIT = 'IN_TRANSIT', 'In Transit'
        DELIVERED = 'DELIVERED', 'Delivered'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        DISPUTED = 'DISPUTED', 'Disputed'

    order_number = models.CharField(max_length=30, unique=True, default=generate_order_number, db_index=True)
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders')
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.PENDING_PAYMENT, db_index=True)
    source_type = models.CharField(max_length=20, default='CART')  # CART, BID, AUCTION
    source_id = models.CharField(max_length=60, blank=True)

    subtotal_inr = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    platform_fee_inr = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    delivery_charge_inr = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    gst_inr = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    total_inr = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))

    shipping_address = models.JSONField(default=dict, blank=True)
    buyer_notes = models.TextField(blank=True)
    cancellation_reason = models.TextField(blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'f2m_orders'
        ordering = ['-created_at']


class OrderItem(TimestampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_items')
    farmer = models.ForeignKey(FarmerProfile, on_delete=models.PROTECT, related_name='order_items')
    product_name = models.CharField(max_length=180)
    unit = models.CharField(max_length=20, choices=MEASUREMENT_UNITS)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    fulfilled_quantity = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    unit_price_inr = models.DecimalField(max_digits=12, decimal_places=2)
    line_total_inr = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = 'f2m_order_items'


class Invoice(TimestampedModel):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='invoice')
    invoice_number = models.CharField(max_length=30, unique=True, default=generate_invoice_number)
    subtotal_inr = models.DecimalField(max_digits=14, decimal_places=2)
    platform_fee_inr = models.DecimalField(max_digits=12, decimal_places=2)
    delivery_charge_inr = models.DecimalField(max_digits=12, decimal_places=2)
    gst_inr = models.DecimalField(max_digits=12, decimal_places=2)
    total_inr = models.DecimalField(max_digits=14, decimal_places=2)
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'f2m_invoices'
