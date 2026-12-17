from rest_framework import serializers

from .models import CropHistory, FarmDetail


class CropHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CropHistory
        fields = [
            'id', 'farm', 'crop_name', 'variety', 'season', 'year',
            'yield_quantity', 'yield_unit', 'notes', 'created_at',
        ]


class FarmDetailSerializer(serializers.ModelSerializer):
    crop_history = CropHistorySerializer(many=True, read_only=True)

    class Meta:
        model = FarmDetail
        fields = [
            'id', 'farmer', 'farm_name', 'state', 'district', 'taluka',
            'village', 'pincode', 'survey_number', 'total_acres', 'irrigated_acres',
            'irrigation_type', 'soil_type', 'farming_method', 'latitude',
            'longitude', 'is_primary', 'crop_history', 'created_at',
        ]
        read_only_fields = ['farmer']
