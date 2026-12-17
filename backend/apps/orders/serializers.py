from rest_framework import serializers

from .models import Invoice, Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    farmer_name = serializers.CharField(source='farmer.farm_display_name', read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'farmer', 'farmer_name', 'product_name',
            'unit', 'quantity', 'fulfilled_quantity', 'unit_price_inr', 'line_total_inr',
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'subtotal_inr', 'platform_fee_inr',
            'delivery_charge_inr', 'gst_inr', 'total_inr', 'issued_at',
        ]


class OrderSerializer(serializers.ModelSerializer):
    buyer_name = serializers.CharField(source='buyer.full_name', read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    invoice = InvoiceSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'buyer', 'buyer_name', 'status',
            'source_type', 'source_id', 'subtotal_inr', 'platform_fee_inr',
            'delivery_charge_inr', 'gst_inr', 'total_inr', 'shipping_address',
            'buyer_notes', 'cancellation_reason', 'confirmed_at', 'delivered_at',
            'completed_at', 'items', 'invoice', 'created_at',
        ]
        read_only_fields = ['order_number', 'buyer', 'status']
