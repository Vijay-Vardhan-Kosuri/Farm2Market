from celery import shared_task
from django.db.models import F

from apps.notifications.services import create_notification

from .models import Inventory


@shared_task
def check_low_stock_alerts():
    low_items = Inventory.objects.select_related('product', 'product__farmer__user').filter(
        total_quantity__lte=F('reserved_quantity') + F('low_stock_threshold')
    )
    for inv in low_items:
        create_notification(
            user=inv.product.farmer.user,
            title='Low Stock Reminder',
            message=f'{inv.product.name} available stock is {inv.available_quantity} {inv.product.unit}.',
            category='INVENTORY',
            reference_id=str(inv.product_id),
        )
    return low_items.count()
