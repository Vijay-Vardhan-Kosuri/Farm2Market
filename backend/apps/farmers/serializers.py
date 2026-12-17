from rest_framework import serializers

from .models import FarmerDocument, FarmerProfile


class FarmerDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = FarmerDocument
        fields = [
            'id', 'farmer', 'document_type', 'document_number', 'file',
            'document_url', 'verification_status', 'reviewer_notes', 'created_at',
        ]
        read_only_fields = ['farmer', 'verification_status', 'reviewer_notes', 'created_at']


class FarmerProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    full_name = serializers.CharField(source='user.full_name', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    state = serializers.CharField(source='user.state', read_only=True)
    city = serializers.CharField(source='user.city', read_only=True)
    documents = FarmerDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = FarmerProfile
        fields = [
            'id', 'user', 'email', 'full_name', 'phone', 'state', 'city',
            'farm_display_name', 'bio', 'experience_years', 'aadhaar_last4',
            'pan_number', 'bank_account_holder', 'bank_account_number',
            'bank_ifsc', 'bank_name', 'upi_id', 'verification_status',
            'verified_at', 'rejection_reason', 'rating_avg', 'total_reviews',
            'reputation_score', 'documents', 'created_at',
        ]
        read_only_fields = [
            'user', 'verification_status', 'verified_at', 'rejection_reason',
            'rating_avg', 'total_reviews', 'reputation_score',
        ]


class PublicFarmerDirectorySerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.full_name', read_only=True)
    state = serializers.CharField(source='user.state', read_only=True)
    city = serializers.CharField(source='user.city', read_only=True)

    class Meta:
        model = FarmerProfile
        fields = [
            'id', 'full_name', 'state', 'city', 'farm_display_name', 'bio',
            'experience_years', 'verification_status', 'rating_avg',
            'total_reviews', 'reputation_score', 'created_at',
        ]


class FarmerVerificationDecisionSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(choices=['APPROVED', 'REJECTED', 'UNDER_REVIEW'])
    reason = serializers.CharField(required=False, allow_blank=True, default='')
