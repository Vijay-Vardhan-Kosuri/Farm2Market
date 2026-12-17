from rest_framework import serializers

from .models import CommissionConfig, FinancialReconciliation, Settlement


class CommissionConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommissionConfig
        fields = ['id', 'name', 'rate_percent', 'is_active', 'updated_at']


class SettlementSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    farmer_name = serializers.CharField(source='farmer.farm_display_name', read_only=True)

    class Meta:
        model = Settlement
        fields = [
            'id', 'order', 'order_number', 'farmer', 'farmer_name',
            'settlement_reference', 'gross_amount_inr', 'commission_amount_inr',
            'deductions_inr', 'net_payable_inr', 'status', 'payout_utr',
            'settled_at', 'notes', 'created_at',
        ]
        read_only_fields = ['settlement_reference', 'settled_at']


class FinancialReconciliationSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialReconciliation
        fields = [
            'id', 'period_start', 'period_end', 'total_gross_payments_inr',
            'total_refunds_inr', 'total_commissions_inr', 'total_settlements_inr',
            'discrepancy_inr', 'status', 'notes', 'created_at',
        ]
