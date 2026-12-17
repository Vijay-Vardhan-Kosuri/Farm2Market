from rest_framework import serializers

from .models import CertificationRecord, QualityInspection, QualityReport


class QualityReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = QualityReport
        fields = [
            'id', 'inspection', 'assigned_grade', 'moisture_percent',
            'purity_percent', 'foreign_matter_percent', 'pesticide_residue_clear',
            'remarks', 'evidence_photo', 'evidence_url', 'is_locked', 'created_at',
        ]
        read_only_fields = ['inspection', 'is_locked']


class QualityInspectionSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    inspector_name = serializers.CharField(source='inspector.full_name', read_only=True, default='')
    report = QualityReportSerializer(read_only=True)

    class Meta:
        model = QualityInspection
        fields = [
            'id', 'product', 'product_name', 'harvest_batch', 'requested_by',
            'inspector', 'inspector_name', 'status', 'scheduled_date',
            'completed_at', 'notes', 'report', 'created_at',
        ]
        read_only_fields = ['requested_by', 'completed_at']


class CertificationRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = CertificationRecord
        fields = [
            'id', 'farmer', 'product', 'certification_name', 'certificate_number',
            'issuing_authority', 'issued_date', 'valid_until', 'document_url',
            'is_verified', 'created_at',
        ]
        read_only_fields = ['is_verified']
