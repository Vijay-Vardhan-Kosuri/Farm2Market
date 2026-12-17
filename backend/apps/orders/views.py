from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.notifications.services import create_notification
from apps.rbac.permissions import HasRBACPermission

from .models import Order
from .serializers import OrderSerializer
from .services import cancel_order, create_order_from_cart, mark_order_completed


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['orders.create', 'orders.fulfil', 'orders.view_all'],
        'POST': ['orders.create'],
        'cancel': ['orders.create', 'orders.view_all'],
        'update_fulfilment': ['orders.fulfil', 'orders.view_all'],
        'confirm_receipt': ['orders.create'],
    }
    filterset_fields = ['status', 'source_type']
    search_fields = ['order_number', 'buyer__full_name', 'buyer__email']

    def get_queryset(self):
        user = self.request.user
        qs = Order.objects.select_related('buyer', 'invoice').prefetch_related('items', 'items__farmer')
        if (
            user.has_role('PLATFORM_ADMIN')
            or user.has_role('SUPER_ADMIN')
            or user.has_role('FINANCE_MANAGER')
            or user.has_role('LOGISTICS_MANAGER')
            or user.has_role('CUSTOMER_SUPPORT')
        ):
            return qs
        if user.has_role('FARMER'):
            return qs.filter(Q(items__farmer__user=user) | Q(buyer=user)).distinct()
        return qs.filter(buyer=user)

    def create(self, request, *args, **kwargs):
        order = create_order_from_cart(
            buyer=request.user,
            shipping_address=request.data.get('shipping_address', {}),
            notes=request.data.get('buyer_notes', ''),
        )
        log_audit_event(
            actor=request.user,
            action='ORDER_CREATED',
            resource_type='Order',
            resource_id=str(order.id),
            request=request,
            details={'order_number': order.order_number, 'total_inr': str(order.total_inr)},
        )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.buyer != request.user and not request.user.has_role('PLATFORM_ADMIN') and not request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('Not authorized to cancel this order.')
        reason = request.data.get('reason', 'Cancelled by buyer')
        order = cancel_order(order=order, actor=request.user, reason=reason)
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'], url_path='fulfilment')
    def update_fulfilment(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get('status')
        allowed = {Order.Status.PACKING, Order.Status.READY_FOR_PICKUP}
        if new_status not in allowed:
            raise ValidationError(f'Status must be one of: {", ".join(allowed)}.')
        order.status = new_status
        order.save(update_fields=['status', 'updated_at'])
        create_notification(
            user=order.buyer,
            title='Order Fulfilment Update',
            message=f'Order #{order.order_number} is now {new_status.replace("_", " ").title()}.',
            category='ORDER',
            reference_id=str(order.id),
        )
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'], url_path='confirm-receipt')
    def confirm_receipt(self, request, pk=None):
        order = self.get_object()
        if order.buyer != request.user:
            raise PermissionDenied('Only the buyer can confirm delivery receipt.')
        order = mark_order_completed(order=order, actor=request.user)
        return Response(OrderSerializer(order).data)
