from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.notifications.services import create_notification
from apps.orders.models import Order
from apps.payments.models import Payment, Refund
from apps.rbac.permissions import HasRBACPermission

from .models import Dispute


class DisputeSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    raised_by_name = serializers.CharField(source='raised_by.full_name', read_only=True)

    class Meta:
        model = Dispute
        fields = [
            'id', 'dispute_number', 'order', 'order_number', 'raised_by',
            'raised_by_name', 'dispute_type', 'status', 'description',
            'evidence_url', 'claimed_refund_inr', 'resolution_notes',
            'resolved_at', 'created_at',
        ]
        read_only_fields = ['dispute_number', 'raised_by', 'status', 'resolved_at']


class DisputeViewSet(viewsets.ModelViewSet):
    serializer_class = DisputeSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['disputes.create', 'disputes.resolve'],
        'POST': ['disputes.create'],
        'escalate': ['disputes.resolve'],
        'resolve': ['disputes.resolve'],
    }
    filterset_fields = ['status', 'dispute_type', 'order']

    def get_queryset(self):
        user = self.request.user
        qs = Dispute.objects.select_related('order', 'raised_by')
        if (
            user.has_role('CUSTOMER_SUPPORT')
            or user.has_role('FINANCE_MANAGER')
            or user.has_role('PLATFORM_ADMIN')
            or user.has_role('SUPER_ADMIN')
        ):
            return qs
        return qs.filter(raised_by=user)

    def perform_create(self, serializer):
        dispute = serializer.save(raised_by=self.request.user)
        dispute.order.status = Order.Status.DISPUTED
        dispute.order.save(update_fields=['status', 'updated_at'])

    @action(detail=True, methods=['post'])
    def escalate(self, request, pk=None):
        dispute = self.get_object()
        dispute.status = Dispute.Status.ESCALATED
        dispute.save(update_fields=['status', 'updated_at'])
        return Response(DisputeSerializer(dispute).data)

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        dispute = self.get_object()
        approve_refund = bool(request.data.get('approve_refund', False))
        notes = request.data.get('resolution_notes', '')
        dispute.resolved_by = request.user
        dispute.resolution_notes = notes
        dispute.resolved_at = timezone.now()
        dispute.status = Dispute.Status.RESOLVED_REFUND if approve_refund else Dispute.Status.RESOLVED_REJECTED
        dispute.save()

        if approve_refund and dispute.claimed_refund_inr > 0:
            payment = Payment.objects.filter(order=dispute.order, status=Payment.Status.SUCCESS).first()
            if payment:
                Refund.objects.create(
                    payment=payment,
                    order=dispute.order,
                    requested_by=dispute.raised_by,
                    amount_inr=dispute.claimed_refund_inr,
                    reason=f'Dispute {dispute.dispute_number}: {notes}',
                    status=Refund.Status.APPROVED,
                )

        log_audit_event(
            actor=request.user,
            action='DISPUTE_RESOLVED',
            resource_type='Dispute',
            resource_id=str(dispute.id),
            request=request,
            details={'approve_refund': approve_refund},
        )
        create_notification(
            user=dispute.raised_by,
            title=f'Dispute {dispute.dispute_number} Resolved',
            message=f'Your dispute has been resolved ({dispute.status}). {notes}',
            category='DISPUTE',
            reference_id=str(dispute.id),
        )
        return Response(DisputeSerializer(dispute).data)
