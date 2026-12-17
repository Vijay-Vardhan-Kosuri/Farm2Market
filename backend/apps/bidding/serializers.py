from rest_framework import serializers

from .models import Bid, BidHistory, ProcurementRequest


class BidHistorySerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source='actor.full_name', read_only=True, default='')

    class Meta:
        model = BidHistory
        fields = ['id', 'actor', 'actor_name', 'action', 'price_per_unit_inr', 'quantity', 'message', 'created_at']


class BidSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_unit = serializers.CharField(source='product.unit', read_only=True)
    buyer_name = serializers.CharField(source='buyer.full_name', read_only=True)
    farmer_name = serializers.CharField(source='product.farmer.farm_display_name', read_only=True)
    history = BidHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Bid
        fields = [
            'id', 'buyer', 'buyer_name', 'product', 'product_name', 'product_unit',
            'farmer_name', 'requested_quantity', 'proposed_price_inr',
            'counter_price_inr', 'agreed_price_inr', 'status',
            'buyer_notes', 'farmer_notes', 'expires_at', 'history', 'created_at',
        ]
        read_only_fields = ['buyer', 'counter_price_inr', 'agreed_price_inr', 'status', 'farmer_notes']


class ProcurementRequestSerializer(serializers.ModelSerializer):
    buyer_name = serializers.CharField(source='buyer.full_name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = ProcurementRequest
        fields = [
            'id', 'buyer', 'buyer_name', 'title', 'category', 'category_name',
            'required_quantity', 'unit', 'target_price_inr', 'delivery_state',
            'delivery_district', 'delivery_by_date', 'frequency', 'status',
            'specifications', 'created_at',
        ]
        read_only_fields = ['buyer', 'status']
