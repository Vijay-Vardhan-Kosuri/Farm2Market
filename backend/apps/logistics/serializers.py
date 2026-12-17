from rest_framework import serializers

from .models import DeliveryAssignment, DeliveryTracking, Shipment


class DeliveryTrackingSerializer(serializers.ModelSerializer):
    updated_by_name = serializers.CharField(source='updated_by.full_name', read_only=True, default='')

    class Meta:
        model = DeliveryTracking
        fields = ['id', 'status', 'location', 'remarks', 'updated_by_name', 'created_at']


class DeliveryAssignmentSerializer(serializers.ModelSerializer):
    partner_name = serializers.CharField(source='delivery_partner.full_name', read_only=True)
    partner_email = serializers.EmailField(source='delivery_partner.email', read_only=True)

    class Meta:
        model = DeliveryAssignment
        fields = ['id', 'shipment', 'delivery_partner', 'partner_name', 'partner_email', 'notes', 'created_at']


class ShipmentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    assignment = DeliveryAssignmentSerializer(read_only=True)
    tracking_events = DeliveryTrackingSerializer(many=True, read_only=True)

    class Meta:
        model = Shipment
        fields = [
            'id', 'order', 'order_number', 'tracking_number', 'status',
            'vehicle_number', 'transporter_name', 'pickup_address',
            'delivery_address', 'scheduled_pickup_at', 'estimated_delivery_at',
            'shipping_cost_inr', 'proof_of_delivery_url', 'recipient_signature_name',
            'delivered_at', 'assignment', 'tracking_events', 'created_at',
        ]
        read_only_fields = ['tracking_number', 'delivered_at']
