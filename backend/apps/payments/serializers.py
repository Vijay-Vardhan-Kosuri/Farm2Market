from rest_framework import serializers

from .models import Payment, PaymentTransaction, Refund


class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = ['id', 'idempotency_key', 'gateway_txn_id', 'event_type', 'amount_inr', 'created_at']


class PaymentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    transactions = PaymentTransactionSerializer(many=True, read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'order', 'order_number', 'buyer', 'payment_reference',
            'gateway_name', 'gateway_order_id', 'payment_method', 'amount_inr',
            'currency', 'status', 'is_mock', 'receipt_number', 'paid_at',
            'failure_reason', 'transactions', 'created_at',
        ]
        read_only_fields = ['buyer', 'payment_reference', 'status', 'receipt_number', 'paid_at']


class RefundSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)

    class Meta:
        model = Refund
        fields = [
            'id', 'payment', 'order', 'order_number', 'requested_by',
            'processed_by', 'amount_inr', 'reason', 'status',
            'refund_reference', 'decision_notes', 'processed_at', 'created_at',
        ]
        read_only_fields = ['requested_by', 'processed_by', 'status', 'refund_reference', 'processed_at']
