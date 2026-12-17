from rest_framework import serializers

from .models import HarvestBatch, Inventory, InventoryMovement


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    unit = serializers.CharField(source='product.unit', read_only=True)
    available_quantity = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Inventory
        fields = [
            'id', 'product', 'product_name', 'unit', 'total_quantity',
            'reserved_quantity', 'available_quantity', 'low_stock_threshold',
            'is_low_stock', 'updated_at',
        ]
        read_only_fields = ['product', 'reserved_quantity']


class HarvestBatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = HarvestBatch
        fields = [
            'id', 'product', 'batch_code', 'harvest_date', 'expiry_date',
            'initial_quantity', 'remaining_quantity', 'storage_location',
            'notes', 'created_at',
        ]


class InventoryMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryMovement
        fields = [
            'id', 'inventory', 'movement_type', 'quantity', 'balance_after',
            'reserved_after', 'reference_type', 'reference_id', 'notes', 'created_at',
        ]
