from rest_framework import serializers

from .models import BusinessAddress, BusinessProfile, BuyerProfile


class BusinessAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessAddress
        fields = [
            'id', 'buyer', 'label', 'recipient_name', 'phone',
            'address_line1', 'address_line2', 'city', 'district',
            'state', 'pincode', 'is_default', 'created_at',
        ]
        read_only_fields = ['buyer']


class BusinessProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessProfile
        fields = [
            'id', 'buyer', 'business_name', 'gstin', 'pan_number',
            'fssai_license', 'registration_number', 'annual_procurement_inr',
            'contact_person', 'created_at',
        ]
        read_only_fields = ['buyer']


class BuyerProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    full_name = serializers.CharField(source='user.full_name', read_only=True)
    business_profile = BusinessProfileSerializer(read_only=True)
    addresses = BusinessAddressSerializer(many=True, read_only=True)

    class Meta:
        model = BuyerProfile
        fields = [
            'id', 'user', 'email', 'full_name', 'buyer_category',
            'verification_status', 'verified_at', 'rejection_reason',
            'procurement_preferences', 'business_profile', 'addresses', 'created_at',
        ]
        read_only_fields = ['user', 'verification_status', 'verified_at', 'rejection_reason']
