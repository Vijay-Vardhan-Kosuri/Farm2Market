from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.notifications.services import create_notification
from apps.products.models import Product
from apps.rbac.permissions import HasRBACPermission

from .models import CertificationRecord, QualityInspection, QualityReport
from .serializers import (
    CertificationRecordSerializer,
    QualityInspectionSerializer,
    QualityReportSerializer,
)


class QualityInspectionViewSet(viewsets.ModelViewSet):
    queryset = QualityInspection.objects.select_related('product', 'inspector', 'report').all()
    serializer_class = QualityInspectionSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['quality.inspect', 'products.create', 'products.approve'],
        'POST': ['products.create', 'products.approve', 'quality.inspect'],
        'PATCH': ['quality.inspect'],
        'submit_report': ['quality.inspect'],
    }
    filterset_fields = ['status', 'product', 'inspector']

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=['post'], url_path='submit-report')
    def submit_report(self, request, pk=None):
        inspection = self.get_object()
        serializer = QualityReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        passed = request.data.get('passed', True)

        report, _ = QualityReport.objects.update_or_create(
            inspection=inspection,
            defaults={**serializer.validated_data, 'is_locked': True},
        )
        inspection.inspector = request.user
        inspection.status = QualityInspection.Status.PASSED if passed else QualityInspection.Status.FAILED
        inspection.completed_at = timezone.now()
        inspection.save()

        product = inspection.product
        product.quality_grade = report.assigned_grade
        if passed:
            product.approval_status = Product.ApprovalStatus.PENDING_APPROVAL
        else:
            product.approval_status = Product.ApprovalStatus.REJECTED
            product.rejection_reason = f'Failed quality inspection: {report.remarks}'
        product.save()

        log_audit_event(
            actor=request.user,
            action='QUALITY_REPORT_SUBMITTED',
            resource_type='QualityInspection',
            resource_id=str(inspection.id),
            request=request,
            details={'grade': report.assigned_grade, 'passed': passed},
        )
        create_notification(
            user=product.farmer.user,
            title='Quality Inspection Completed',
            message=f'Inspection for "{product.name}" completed with grade {report.assigned_grade} ({inspection.status}).',
            category='QUALITY',
            reference_id=str(inspection.id),
        )
        return Response(QualityInspectionSerializer(inspection).data, status=status.HTTP_201_CREATED)


class CertificationRecordViewSet(viewsets.ModelViewSet):
    queryset = CertificationRecord.objects.select_related('farmer', 'product').all()
    serializer_class = CertificationRecordSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['quality.certify', 'farmers.manage_own', 'products.approve'],
        'POST': ['quality.certify', 'farmers.manage_own'],
        'verify': ['quality.certify'],
    }

    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        cert = self.get_object()
        cert.is_verified = True
        cert.verified_by = request.user
        cert.save()
        return Response(CertificationRecordSerializer(cert).data)
