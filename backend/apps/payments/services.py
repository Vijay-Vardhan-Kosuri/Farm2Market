import uuid

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.notifications.services import create_notification
from apps.orders.services import confirm_order_payment

from .models import Payment, PaymentTransaction, Refund


@transaction.atomic
def initiate_payment(*, order, buyer, payment_method: str = Payment.Method.UPI) -> Payment:
    payment = Payment.objects.create(
        order=order,
        buyer=buyer,
        payment_method=payment_method,
        amount_inr=order.total_inr,
        gateway_order_id=f"SBX-{uuid.uuid4().hex[:10].upper()}",
        status=Payment.Status.INITIATED,
        is_mock=True,
    )
    PaymentTransaction.objects.create(
        payment=payment,
        idempotency_key=f"INIT-{payment.payment_reference}",
        event_type='INITIATED',
        amount_inr=payment.amount_inr,
        raw_payload={'mode': 'sandbox', 'order_number': order.order_number},
    )
    return payment


@transaction.atomic
def verify_payment_idempotent(*, payment_id: int, idempotency_key: str, gateway_txn_id: str, success: bool = True, failure_reason: str = ''):
    """
    Idempotently verify a payment callback or webhook.
    Duplicate calls with the same `idempotency_key` return the existing state
    without creating duplicate financial transactions.
    """
    payment = Payment.objects.select_for_update().select_related('order', 'buyer').get(pk=payment_id)
    if PaymentTransaction.objects.filter(idempotency_key=idempotency_key).exists():
        return payment, False  # Duplicate callback safely ignored

    if success:
        payment.status = Payment.Status.SUCCESS
        payment.paid_at = timezone.now()
        payment.receipt_number = f"RCPT-{uuid.uuid4().hex[:10].upper()}"
        payment.save(update_fields=['status', 'paid_at', 'receipt_number', 'updated_at'])
        PaymentTransaction.objects.create(
            payment=payment,
            idempotency_key=idempotency_key,
            gateway_txn_id=gateway_txn_id,
            event_type='CAPTURED',
            amount_inr=payment.amount_inr,
            raw_payload={'gateway_txn_id': gateway_txn_id, 'status': 'SUCCESS'},
        )
        confirm_order_payment(order=payment.order)
        create_notification(
            user=payment.buyer,
            title='Payment Successful (Sandbox)',
            message=f'Payment of ₹{payment.amount_inr} for Order #{payment.order.order_number} verified. Receipt: {payment.receipt_number}.',
            category='PAYMENT',
            reference_id=str(payment.id),
        )
    else:
        payment.status = Payment.Status.FAILED
        payment.failure_reason = failure_reason
        payment.save(update_fields=['status', 'failure_reason', 'updated_at'])
        PaymentTransaction.objects.create(
            payment=payment,
            idempotency_key=idempotency_key,
            gateway_txn_id=gateway_txn_id,
            event_type='FAILED',
            amount_inr=payment.amount_inr,
            raw_payload={'reason': failure_reason},
        )
    return payment, True


@transaction.atomic
def process_refund(*, refund: Refund, finance_user, approve: bool, notes: str = ''):
    if refund.status not in (Refund.Status.REQUESTED, Refund.Status.APPROVED):
        raise ValidationError('Refund has already been finalized.')
    refund.processed_by = finance_user
    refund.decision_notes = notes
    refund.processed_at = timezone.now()
    if approve:
        refund.status = Refund.Status.PROCESSED
        refund.payment.status = Payment.Status.REFUNDED
        refund.payment.save(update_fields=['status', 'updated_at'])
        PaymentTransaction.objects.create(
            payment=refund.payment,
            idempotency_key=f"REFUND-{refund.refund_reference}",
            event_type='REFUNDED',
            amount_inr=refund.amount_inr,
            raw_payload={'refund_reference': refund.refund_reference, 'notes': notes},
        )
        create_notification(
            user=refund.payment.buyer,
            title='Refund Processed',
            message=f'Your refund of ₹{refund.amount_inr} (Ref: {refund.refund_reference}) has been processed.',
            category='PAYMENT',
            reference_id=str(refund.id),
        )
    else:
        refund.status = Refund.Status.REJECTED
    refund.save()
    return refund
