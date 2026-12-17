from collections import defaultdict
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.notifications.services import create_notification

from .models import CommissionConfig, Settlement


def get_active_commission_rate() -> Decimal:
    cfg = CommissionConfig.objects.filter(is_active=True).order_by('-updated_at').first()
    if cfg:
        return cfg.rate_percent / Decimal('100.00')
    return Decimal(str(settings.PLATFORM_COMMISSION_RATE))


@transaction.atomic
def create_settlements_for_order(order):
    """Create farmer settlements idempotently when an order is completed."""
    rate = get_active_commission_rate()
    farmer_totals = defaultdict(Decimal)
    farmer_map = {}
    for item in order.items.select_related('farmer', 'farmer__user').all():
        farmer_totals[item.farmer_id] += item.line_total_inr
        farmer_map[item.farmer_id] = item.farmer

    created = []
    for farmer_id, gross in farmer_totals.items():
        farmer = farmer_map[farmer_id]
        commission = (gross * rate).quantize(Decimal('0.01'))
        net = max(Decimal('0.00'), gross - commission)
        settlement, was_created = Settlement.objects.get_or_create(
            order=order,
            farmer=farmer,
            defaults={
                'gross_amount_inr': gross,
                'commission_amount_inr': commission,
                'deductions_inr': Decimal('0.00'),
                'net_payable_inr': net,
                'status': Settlement.Status.PENDING,
            },
        )
        if was_created:
            created.append(settlement)
            create_notification(
                user=farmer.user,
                title='Settlement Initiated',
                message=f'Settlement {settlement.settlement_reference} for Order #{order.order_number}: ₹{net} payable.',
                category='SETTLEMENT',
                reference_id=str(settlement.id),
            )
    return created


@transaction.atomic
def mark_settlement_paid(*, settlement: Settlement, finance_user, payout_utr: str, notes: str = ''):
    settlement.status = Settlement.Status.SETTLED
    settlement.payout_utr = payout_utr
    settlement.processed_by = finance_user
    settlement.settled_at = timezone.now()
    settlement.notes = notes
    settlement.save()
    create_notification(
        user=settlement.farmer.user,
        title='Settlement Paid',
        message=f'₹{settlement.net_payable_inr} has been settled for {settlement.settlement_reference} (UTR: {payout_utr}).',
        category='SETTLEMENT',
        reference_id=str(settlement.id),
    )
    return settlement
