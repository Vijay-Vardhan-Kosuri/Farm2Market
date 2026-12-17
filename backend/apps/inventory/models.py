from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.products.models import Product


class Inventory(TimestampedModel):
    """Real-time stock tracking per product with reservation support."""

    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory')
    total_quantity = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    reserved_quantity = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    low_stock_threshold = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('10.00'))

    class Meta:
        db_table = 'f2m_inventory'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_quantity__gte=0),
                name='inventory_total_non_negative',
            ),
            models.CheckConstraint(
                condition=models.Q(reserved_quantity__gte=0),
                name='inventory_reserved_non_negative',
            ),
            models.CheckConstraint(
                condition=models.Q(reserved_quantity__lte=models.F('total_quantity')),
                name='inventory_reserved_lte_total',
            ),
        ]

    @property
    def available_quantity(self) -> Decimal:
        return max(Decimal('0.00'), self.total_quantity - self.reserved_quantity)

    @property
    def is_low_stock(self) -> bool:
        return self.available_quantity <= self.low_stock_threshold


class HarvestBatch(TimestampedModel):
    """Tracks individual harvest batches for freshness and expiry management."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='harvest_batches')
    batch_code = models.CharField(max_length=60, unique=True, db_index=True)
    harvest_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    initial_quantity = models.DecimalField(max_digits=12, decimal_places=2)
    remaining_quantity = models.DecimalField(max_digits=12, decimal_places=2)
    storage_location = models.CharField(max_length=150, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_harvest_batches'
        ordering = ['-harvest_date']


class InventoryMovement(TimestampedModel):
    """Immutable ledger of every stock addition, reservation, release, and deduction."""

    class MovementType(models.TextChoices):
        STOCK_IN = 'STOCK_IN', 'Stock Added'
        RESERVE = 'RESERVE', 'Stock Reserved'
        RELEASE = 'RELEASE', 'Reservation Released'
        DEDUCT = 'DEDUCT', 'Stock Deducted (Fulfilled)'
        ADJUSTMENT = 'ADJUSTMENT', 'Manual Adjustment'

    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField(max_length=20, choices=MovementType.choices, db_index=True)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    balance_after = models.DecimalField(max_digits=12, decimal_places=2)
    reserved_after = models.DecimalField(max_digits=12, decimal_places=2)
    reference_type = models.CharField(max_length=50, blank=True)
    reference_id = models.CharField(max_length=80, blank=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_inventory_movements'
        ordering = ['-created_at']
