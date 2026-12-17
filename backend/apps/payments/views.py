import uuid

from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.orders.models import Order
from apps.rbac.permissions import HasRBACPermission

from .models import Payment, Refund
from .serializers import PaymentSerializer, RefundSerializer
from .services import initiate_payment, process_refund, verify_payment_idempotent


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['payments.initiate', 'payments.manage'],
        'initiate': ['payments.initiate'],
        'verify': ['payments.initiate', 'payments.manage'],
    }
    filterset_fields = ['status', 'payment_method', 'order']

    def get_queryset(self):
        user = self.request.user
        qs = Payment.objects.select_related('order', 'buyer').prefetch_related('transactions')
        if user.has_role('FINANCE_MANAGER') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return qs
        return qs.filter(buyer=user)

    @action(detail=False, methods=['post'])
    def initiate(self, request):
        order = get_object_or_404(Order, pk=request.data.get('order_id'))
        if order.buyer != request.user and not request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('You can only pay for your own orders.')
        payment = initiate_payment(
            order=order,
            buyer=request.user,
            payment_method=request.data.get('payment_method', Payment.Method.UPI),
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def verify(self, request):
        payment_id = request.data.get('payment_id')
        payment = get_object_or_404(Payment, pk=payment_id)
        if payment.buyer != request.user and not request.user.has_role('FINANCE_MANAGER') and not request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('Not authorized to verify this payment.')
        idem_key = request.data.get('idempotency_key') or f"VERIFY-{payment.payment_reference}"
        txn_id = request.data.get('gateway_txn_id') or f"TXN-{uuid.uuid4().hex[:10].upper()}"
        success = bool(request.data.get('success', True))
        updated, created = verify_payment_idempotent(
            payment_id=payment.id,
            idempotency_key=idem_key,
            gateway_txn_id=txn_id,
            success=success,
            failure_reason=request.data.get('failure_reason', ''),
        )
        return Response({
            'payment': PaymentSerializer(updated).data,
            'duplicate_callback': not created,
        })


class PaymentWebhookView(APIView):
    """Idempotent payment webhook endpoint."""
    permission_classes = [AllowAny]

    def post(self, request):
        payment_id = request.data.get('payment_id')
        idem_key = request.data.get('idempotency_key')
        if not payment_id or not idem_key:
            return Response({'detail': 'payment_id and idempotency_key are required.'}, status=status.HTTP_400_BAD_REQUEST)
        payment, created = verify_payment_idempotent(
            payment_id=payment_id,
            idempotency_key=idem_key,
            gateway_txn_id=request.data.get('gateway_txn_id', f"WH-{uuid.uuid4().hex[:8]}"),
            success=bool(request.data.get('success', True)),
        )
        return Response({
            'status': payment.status,
            'duplicate': not created,
        })


class RefundViewSet(viewsets.ModelViewSet):
    serializer_class = RefundSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['payments.initiate', 'payments.manage', 'disputes.resolve'],
        'POST': ['payments.initiate', 'payments.manage', 'disputes.resolve'],
        'decide': ['payments.manage'],
    }

    def get_queryset(self):
        user = self.request.user
        qs = Refund.objects.select_related('payment', 'order')
        if user.has_role('FINANCE_MANAGER') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return qs
        return qs.filter(requested_by=user)

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=['post'])
    def decide(self, request, pk=None):
        refund = self.get_object()
        approve = bool(request.data.get('approve', True))
        notes = request.data.get('notes', '')
        updated = process_refund(refund=refund, finance_user=request.user, approve=approve, notes=notes)
        log_audit_event(
            actor=request.user,
            action='REFUND_APPROVED' if approve else 'REFUND_REJECTED',
            resource_type='Refund',
            resource_id=str(refund.id),
            request=request,
        )
        return Response(RefundSerializer(updated).data)
