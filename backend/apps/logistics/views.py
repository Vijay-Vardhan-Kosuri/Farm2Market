from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.notifications.services import create_notification
from apps.orders.models import Order
from apps.rbac.permissions import HasRBACPermission

from .models import DeliveryAssignment, DeliveryTracking, Shipment
from .serializers import DeliveryTrackingSerializer, ShipmentSerializer

User = get_user_model()


class ShipmentViewSet(viewsets.ModelViewSet):
    serializer_class = ShipmentSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['logistics.view_all', 'logistics.deliver', 'orders.create', 'orders.fulfil'],
        'POST': ['logistics.assign'],
        'assign': ['logistics.assign'],
        'update_status': ['logistics.deliver', 'logistics.assign'],
        'tracking': ['logistics.view_all', 'logistics.deliver', 'orders.create', 'orders.fulfil'],
    }
    filterset_fields = ['status', 'order']
    search_fields = ['tracking_number', 'order__order_number', 'vehicle_number']

    def get_queryset(self):
        user = self.request.user
        qs = Shipment.objects.select_related('order', 'order__buyer', 'assignment', 'assignment__delivery_partner').prefetch_related('tracking_events')
        if user.has_role('LOGISTICS_MANAGER') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return qs
        if user.has_role('DELIVERY_PARTNER'):
            return qs.filter(assignment__delivery_partner=user)
        if user.has_role('FARMER'):
            return qs.filter(order__items__farmer__user=user).distinct()
        return qs.filter(order__buyer=user)

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        shipment = self.get_object()
        partner = get_object_or_404(User, pk=request.data.get('delivery_partner_id'))
        DeliveryAssignment.objects.update_or_create(
            shipment=shipment,
            defaults={
                'delivery_partner': partner,
                'assigned_by': request.user,
                'notes': request.data.get('notes', ''),
            },
        )
        shipment.status = Shipment.Status.ASSIGNED
        shipment.vehicle_number = request.data.get('vehicle_number', shipment.vehicle_number)
        shipment.transporter_name = request.data.get('transporter_name', shipment.transporter_name)
        shipment.save()
        DeliveryTracking.objects.create(
            shipment=shipment,
            status=Shipment.Status.ASSIGNED,
            location=request.data.get('location', 'Dispatch Hub'),
            remarks=f'Assigned to {partner.full_name}',
            updated_by=request.user,
        )
        create_notification(
            user=partner,
            title='New Delivery Assignment',
            message=f'You have been assigned shipment {shipment.tracking_number} for Order #{shipment.order.order_number}.',
            category='LOGISTICS',
            reference_id=str(shipment.id),
        )
        return Response(ShipmentSerializer(shipment).data)

    @action(detail=True, methods=['post'], url_path='update-status')
    def update_status(self, request, pk=None):
        shipment = self.get_object()
        new_status = request.data.get('status')
        location = request.data.get('location', '')
        remarks = request.data.get('remarks', '')
        shipment.status = new_status
        if new_status == Shipment.Status.DELIVERED:
            shipment.delivered_at = timezone.now()
            shipment.proof_of_delivery_url = request.data.get('proof_of_delivery_url', shipment.proof_of_delivery_url)
            shipment.recipient_signature_name = request.data.get('recipient_signature_name', '')
            shipment.order.status = Order.Status.DELIVERED
            shipment.order.delivered_at = shipment.delivered_at
            shipment.order.save(update_fields=['status', 'delivered_at', 'updated_at'])
        elif new_status in (Shipment.Status.PICKED_UP, Shipment.Status.IN_TRANSIT):
            shipment.order.status = Order.Status.IN_TRANSIT
            shipment.order.save(update_fields=['status', 'updated_at'])
        shipment.save()
        DeliveryTracking.objects.create(
            shipment=shipment,
            status=new_status,
            location=location,
            remarks=remarks,
            updated_by=request.user,
        )
        create_notification(
            user=shipment.order.buyer,
            title='Shipment Tracking Update',
            message=f'Shipment {shipment.tracking_number} is now {new_status.replace("_", " ").title()} ({location}).',
            category='LOGISTICS',
            reference_id=str(shipment.id),
        )
        return Response(ShipmentSerializer(shipment).data)

    @action(detail=True, methods=['get'])
    def tracking(self, request, pk=None):
        shipment = self.get_object()
        return Response(DeliveryTrackingSerializer(shipment.tracking_events.all(), many=True).data)
