import uuid
from decimal import Decimal

from django.db.models import Sum
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.payments.models import Payment, Refund
from apps.rbac.permissions import HasRBACPermission

from .models import CommissionConfig, FinancialReconciliation, Settlement
from .serializers import (
    CommissionConfigSerializer,
    FinancialReconciliationSerializer,
    SettlementSerializer,
)
from .services import mark_settlement_paid


class SettlementViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SettlementSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['settlements.view_own', 'settlements.manage'],
        'payout': ['settlements.manage'],
        'approve': ['settlements.manage'],
    }
    filterset_fields = ['status', 'farmer']

    def get_queryset(self):
        user = self.request.user
        qs = Settlement.objects.select_related('order', 'farmer', 'farmer__user')
        if user.has_role('FINANCE_MANAGER') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return qs
        return qs.filter(farmer__user=user)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        s = self.get_object()
        s.status = Settlement.Status.APPROVED
        s.processed_by = request.user
        s.save(update_fields=['status', 'processed_by', 'updated_at'])
        return Response(SettlementSerializer(s).data)

    @action(detail=True, methods=['post'])
    def payout(self, request, pk=None):
        s = self.get_object()
        utr = request.data.get('payout_utr') or f"UTR{uuid.uuid4().hex[:12].upper()}"
        updated = mark_settlement_paid(
            settlement=s,
            finance_user=request.user,
            payout_utr=utr,
            notes=request.data.get('notes', 'Settled via sandbox bank transfer'),
        )
        log_audit_event(
            actor=request.user,
            action='SETTLEMENT_PAID',
            resource_type='Settlement',
            resource_id=str(s.id),
            request=request,
            details={'utr': utr, 'amount_inr': str(s.net_payable_inr)},
        )
        return Response(SettlementSerializer(updated).data)


class CommissionConfigViewSet(viewsets.ModelViewSet):
    queryset = CommissionConfig.objects.all()
    serializer_class = CommissionConfigSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['commissions.manage', 'settlements.manage'],
        'POST': ['commissions.manage'],
        'PATCH': ['commissions.manage'],
        'PUT': ['commissions.manage'],
    }

    def perform_create(self, serializer):
        serializer.save(updated_by=self.request.user)


class ReconciliationViewSet(viewsets.ModelViewSet):
    queryset = FinancialReconciliation.objects.all()
    serializer_class = FinancialReconciliationSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['payments.manage', 'settlements.manage'],
        'POST': ['payments.manage', 'settlements.manage'],
    }

    def create(self, request, *args, **kwargs):
        start = request.data.get('period_start')
        end = request.data.get('period_end')
        payments_sum = Payment.objects.filter(
            status=Payment.Status.SUCCESS, created_at__date__gte=start, created_at__date__lte=end
        ).aggregate(total=Sum('amount_inr'))['total'] or Decimal('0.00')
        refunds_sum = Refund.objects.filter(
            status=Refund.Status.PROCESSED, created_at__date__gte=start, created_at__date__lte=end
        ).aggregate(total=Sum('amount_inr'))['total'] or Decimal('0.00')
        comm_sum = Settlement.objects.filter(
            created_at__date__gte=start, created_at__date__lte=end
        ).aggregate(total=Sum('commission_amount_inr'))['total'] or Decimal('0.00')
        settle_sum = Settlement.objects.filter(
            status=Settlement.Status.SETTLED, created_at__date__gte=start, created_at__date__lte=end
        ).aggregate(total=Sum('net_payable_inr'))['total'] or Decimal('0.00')

        rec = FinancialReconciliation.objects.create(
            period_start=start,
            period_end=end,
            total_gross_payments_inr=payments_sum,
            total_refunds_inr=refunds_sum,
            total_commissions_inr=comm_sum,
            total_settlements_inr=settle_sum,
            discrepancy_inr=Decimal('0.00'),
            status='RECONCILED',
            created_by=request.user,
            notes=request.data.get('notes', ''),
        )
        return Response(FinancialReconciliationSerializer(rec).data, status=status.HTTP_201_CREATED)
