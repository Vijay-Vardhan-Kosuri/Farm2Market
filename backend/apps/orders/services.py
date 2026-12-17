from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.carts.models import ShoppingCart
from apps.inventory.services import deduct_reserved_stock, release_stock, reserve_stock
from apps.notifications.services import create_notification

from .models import Invoice, Order, OrderItem


def _compute_charges(subtotal: Decimal):
    platform_fee = (subtotal * Decimal(str(settings.PLATFORM_COMMISSION_RATE))).quantize(Decimal('0.01'))
    delivery = Decimal('150.00') if subtotal < Decimal('5000.00') else Decimal('0.00')
    gst = (platform_fee * Decimal(str(settings.PLATFORM_GST_RATE))).quantize(Decimal('0.01'))
    total = subtotal + platform_fee + delivery + gst
    return platform_fee, delivery, gst, total


@transaction.atomic
def create_order_from_cart(*, buyer, shipping_address: dict, notes: str = '') -> Order:
    cart = ShoppingCart.objects.select_for_update().filter(user=buyer).first()
    if not cart or not cart.items.exists():
        raise ValidationError('Your shopping cart is empty.')

    items = list(cart.items.select_related('product', 'product__farmer', 'product__farmer__user'))
    subtotal = sum((item.product.price_inr * item.quantity for item in items), Decimal('0.00')).quantize(Decimal('0.01'))
    platform_fee, delivery, gst, total = _compute_charges(subtotal)

    order = Order.objects.create(
        buyer=buyer,
        status=Order.Status.PENDING_PAYMENT,
        source_type='CART',
        subtotal_inr=subtotal,
        platform_fee_inr=platform_fee,
        delivery_charge_inr=delivery,
        gst_inr=gst,
        total_inr=total,
        shipping_address=shipping_address or {},
        buyer_notes=notes,
    )

    notified_farmers = set()
    for item in items:
        reserve_stock(
            product_id=item.product_id,
            quantity=item.quantity,
            ref_type='Order',
            ref_id=order.order_number,
            actor=buyer,
        )
        OrderItem.objects.create(
            order=order,
            product=item.product,
            farmer=item.product.farmer,
            product_name=item.product.name,
            unit=item.product.unit,
            quantity=item.quantity,
            unit_price_inr=item.product.price_inr,
            line_total_inr=(item.product.price_inr * item.quantity).quantize(Decimal('0.01')),
        )
        farmer_user = item.product.farmer.user
        if farmer_user.id not in notified_farmers:
            notified_farmers.add(farmer_user.id)
            create_notification(
                user=farmer_user,
                title='New Order Received',
                message=f'Order #{order.order_number} placed by {buyer.full_name} includes your produce.',
                category='ORDER',
                reference_id=str(order.id),
            )

    Invoice.objects.create(
        order=order,
        subtotal_inr=subtotal,
        platform_fee_inr=platform_fee,
        delivery_charge_inr=delivery,
        gst_inr=gst,
        total_inr=total,
    )
    cart.items.all().delete()
    return order


@transaction.atomic
def create_order_from_agreement(*, buyer, product, quantity: Decimal, unit_price_inr: Decimal, source_type: str, source_id: str) -> Order:
    subtotal = (quantity * unit_price_inr).quantize(Decimal('0.01'))
    platform_fee, delivery, gst, total = _compute_charges(subtotal)

    order = Order.objects.create(
        buyer=buyer,
        status=Order.Status.PENDING_PAYMENT,
        source_type=source_type,
        source_id=str(source_id),
        subtotal_inr=subtotal,
        platform_fee_inr=platform_fee,
        delivery_charge_inr=delivery,
        gst_inr=gst,
        total_inr=total,
    )
    reserve_stock(
        product_id=product.id,
        quantity=quantity,
        ref_type='Order',
        ref_id=order.order_number,
        actor=buyer,
    )
    OrderItem.objects.create(
        order=order,
        product=product,
        farmer=product.farmer,
        product_name=product.name,
        unit=product.unit,
        quantity=quantity,
        unit_price_inr=unit_price_inr,
        line_total_inr=subtotal,
    )
    Invoice.objects.create(
        order=order,
        subtotal_inr=subtotal,
        platform_fee_inr=platform_fee,
        delivery_charge_inr=delivery,
        gst_inr=gst,
        total_inr=total,
    )
    return order


@transaction.atomic
def cancel_order(*, order: Order, actor, reason: str = '') -> Order:
    if order.status in (Order.Status.DELIVERED, Order.Status.COMPLETED, Order.Status.CANCELLED):
        raise ValidationError(f'Cannot cancel order in status {order.status}.')
    for item in order.items.all():
        release_stock(
            product_id=item.product_id,
            quantity=item.quantity,
            ref_type='OrderCancel',
            ref_id=order.order_number,
            actor=actor,
        )
    order.status = Order.Status.CANCELLED
    order.cancellation_reason = reason
    order.save(update_fields=['status', 'cancellation_reason', 'updated_at'])
    return order


@transaction.atomic
def mark_order_completed(*, order: Order, actor) -> Order:
    if order.status not in (Order.Status.DELIVERED, Order.Status.IN_TRANSIT, Order.Status.CONFIRMED):
        raise ValidationError(f'Order cannot be completed from status {order.status}.')
    order.status = Order.Status.COMPLETED
    order.completed_at = timezone.now()
    if not order.delivered_at:
        order.delivered_at = order.completed_at
    order.save(update_fields=['status', 'completed_at', 'delivered_at', 'updated_at'])

    from apps.settlements.services import create_settlements_for_order
    create_settlements_for_order(order)
    return order


@transaction.atomic
def confirm_order_payment(*, order: Order):
    if order.status == Order.Status.PENDING_PAYMENT:
        order.status = Order.Status.CONFIRMED
        order.confirmed_at = timezone.now()
        order.save(update_fields=['status', 'confirmed_at', 'updated_at'])
        for item in order.items.all():
            deduct_reserved_stock(
                product_id=item.product_id,
                quantity=item.quantity,
                ref_type='OrderPaid',
                ref_id=order.order_number,
                actor=order.buyer,
            )
            create_notification(
                user=item.farmer.user,
                title='Order Payment Confirmed',
                message=f'Order #{order.order_number} is confirmed and paid. Please begin packing.',
                category='ORDER',
                reference_id=str(order.id),
            )
