from decimal import Decimal

from django.conf import settings
from rest_framework import serializers

from .models import CartItem, ShoppingCart


class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    unit = serializers.CharField(source='product.unit', read_only=True)
    unit_price_inr = serializers.DecimalField(source='product.price_inr', max_digits=12, decimal_places=2, read_only=True)
    farmer_name = serializers.CharField(source='product.farmer.farm_display_name', read_only=True)
    line_total = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_name', 'unit', 'unit_price_inr', 'farmer_name', 'quantity', 'line_total']


class ShoppingCartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    subtotal_inr = serializers.SerializerMethodField()
    platform_fee_inr = serializers.SerializerMethodField()
    delivery_charge_inr = serializers.SerializerMethodField()
    gst_inr = serializers.SerializerMethodField()
    total_inr = serializers.SerializerMethodField()

    class Meta:
        model = ShoppingCart
        fields = [
            'id', 'items', 'subtotal_inr', 'platform_fee_inr',
            'delivery_charge_inr', 'gst_inr', 'total_inr', 'updated_at',
        ]

    def _calc(self, obj):
        subtotal = obj.subtotal()
        if subtotal == 0:
            return Decimal('0.00'), Decimal('0.00'), Decimal('0.00'), Decimal('0.00'), Decimal('0.00')
        platform_fee = (subtotal * Decimal(str(settings.PLATFORM_COMMISSION_RATE))).quantize(Decimal('0.01'))
        delivery = Decimal('150.00') if subtotal < Decimal('5000.00') else Decimal('0.00')
        gst = (platform_fee * Decimal(str(settings.PLATFORM_GST_RATE))).quantize(Decimal('0.01'))
        total = subtotal + platform_fee + delivery + gst
        return subtotal, platform_fee, delivery, gst, total

    def get_subtotal_inr(self, obj): return str(self._calc(obj)[0])
    def get_platform_fee_inr(self, obj): return str(self._calc(obj)[1])
    def get_delivery_charge_inr(self, obj): return str(self._calc(obj)[2])
    def get_gst_inr(self, obj): return str(self._calc(obj)[3])
    def get_total_inr(self, obj): return str(self._calc(obj)[4])
