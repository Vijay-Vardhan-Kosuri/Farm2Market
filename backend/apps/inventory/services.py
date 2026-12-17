from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.notifications.services import create_notification

from .models import Inventory, InventoryMovement


class InsufficientStockError(ValidationError):
    """Raised when requested quantity exceeds available inventory."""


@transaction.atomic
def get_or_create_inventory(product) -> Inventory:
    inv, _ = Inventory.objects.select_for_update().get_or_create(product=product)
    return inv


@transaction.atomic
def add_stock(*, product, quantity: Decimal, actor=None, notes: str = '', ref_type: str = '', ref_id: str = ''):
    if quantity <= 0:
        raise ValidationError('Stock addition quantity must be positive.')
    inv, _ = Inventory.objects.select_for_update().get_or_create(product=product)
    inv.total_quantity += quantity
    inv.save(update_fields=['total_quantity', 'updated_at'])
    InventoryMovement.objects.create(
        inventory=inv,
        movement_type=InventoryMovement.MovementType.STOCK_IN,
        quantity=quantity,
        balance_after=inv.total_quantity,
        reserved_after=inv.reserved_quantity,
        reference_type=ref_type,
        reference_id=str(ref_id),
        performed_by=actor,
        notes=notes,
    )
    return inv


@transaction.atomic
def reserve_stock(*, product_id: int, quantity: Decimal, ref_type: str, ref_id: str, actor=None):
    if quantity <= 0:
        raise ValidationError('Reservation quantity must be positive.')
    inv = Inventory.objects.select_for_update().select_related('product', 'product__farmer__user').get(
        product_id=product_id
    )
    if inv.available_quantity < quantity:
        raise InsufficientStockError(
            f'Insufficient stock for {inv.product.name}. Available: {inv.available_quantity}, Requested: {quantity}.'
        )
    inv.reserved_quantity += quantity
    inv.save(update_fields=['reserved_quantity', 'updated_at'])
    InventoryMovement.objects.create(
        inventory=inv,
        movement_type=InventoryMovement.MovementType.RESERVE,
        quantity=quantity,
        balance_after=inv.total_quantity,
        reserved_after=inv.reserved_quantity,
        reference_type=ref_type,
        reference_id=str(ref_id),
        performed_by=actor,
        notes=f'Reserved for {ref_type} #{ref_id}',
    )
    if inv.is_low_stock:
        create_notification(
            user=inv.product.farmer.user,
            title='Low Stock Alert',
            message=f'{inv.product.name} is running low ({inv.available_quantity} {inv.product.unit} remaining).',
            category='INVENTORY',
            reference_id=str(inv.product_id),
        )
    return inv


@transaction.atomic
def release_stock(*, product_id: int, quantity: Decimal, ref_type: str, ref_id: str, actor=None):
    if quantity <= 0:
        return None
    inv = Inventory.objects.select_for_update().get(product_id=product_id)
    release_qty = min(quantity, inv.reserved_quantity)
    inv.reserved_quantity -= release_qty
    inv.save(update_fields=['reserved_quantity', 'updated_at'])
    InventoryMovement.objects.create(
        inventory=inv,
        movement_type=InventoryMovement.MovementType.RELEASE,
        quantity=release_qty,
        balance_after=inv.total_quantity,
        reserved_after=inv.reserved_quantity,
        reference_type=ref_type,
        reference_id=str(ref_id),
        performed_by=actor,
        notes=f'Released from {ref_type} #{ref_id}',
    )
    return inv


@transaction.atomic
def deduct_reserved_stock(*, product_id: int, quantity: Decimal, ref_type: str, ref_id: str, actor=None):
    if quantity <= 0:
        raise ValidationError('Deduction quantity must be positive.')
    inv = Inventory.objects.select_for_update().get(product_id=product_id)
    if inv.reserved_quantity < quantity or inv.total_quantity < quantity:
        raise InsufficientStockError('Reserved or total stock insufficient for deduction.')
    inv.reserved_quantity -= quantity
    inv.total_quantity -= quantity
    inv.save(update_fields=['reserved_quantity', 'total_quantity', 'updated_at'])
    InventoryMovement.objects.create(
        inventory=inv,
        movement_type=InventoryMovement.MovementType.DEDUCT,
        quantity=quantity,
        balance_after=inv.total_quantity,
        reserved_after=inv.reserved_quantity,
        reference_type=ref_type,
        reference_id=str(ref_id),
        performed_by=actor,
        notes=f'Deducted for {ref_type} #{ref_id}',
    )
    return inv
