import uuid

from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.core.validators import validate_image_file
from apps.orders.models import Order


def generate_tracking_number() -> str:
    return f"TRK-{uuid.uuid4().hex[:10].upper()}"


class Shipment(TimestampedModel):
    class Status(models.TextChoices):
        CREATED = 'CREATED', 'Shipment Created'
        ASSIGNED = 'ASSIGNED', 'Delivery Partner Assigned'
        PICKED_UP = 'PICKED_UP', 'Picked Up from Farm'
        IN_TRANSIT = 'IN_TRANSIT', 'In Transit'
        OUT_FOR_DELIVERY = 'OUT_FOR_DELIVERY', 'Out for Delivery'
        DELIVERED = 'DELIVERED', 'Delivered'
        ISSUE_REPORTED = 'ISSUE_REPORTED', 'Transportation Issue Reported'

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='shipment')
    tracking_number = models.CharField(
        max_length=40, unique=True, default=generate_tracking_number
    )
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.CREATED, db_index=True)
    vehicle_number = models.CharField(max_length=40, blank=True)
    transporter_name = models.CharField(max_length=120, blank=True)
    pickup_address = models.TextField(blank=True)
    delivery_address = models.TextField(blank=True)
    scheduled_pickup_at = models.DateTimeField(null=True, blank=True)
    estimated_delivery_at = models.DateTimeField(null=True, blank=True)
    shipping_cost_inr = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    proof_of_delivery_url = models.URLField(blank=True)
    proof_photo = models.ImageField(
        upload_to='delivery_proofs/', null=True, blank=True, validators=[validate_image_file]
    )
    recipient_signature_name = models.CharField(max_length=120, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'f2m_shipments'
        ordering = ['-created_at']


class DeliveryAssignment(TimestampedModel):
    shipment = models.OneToOneField(Shipment, on_delete=models.CASCADE, related_name='assignment')
    delivery_partner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='delivery_assignments'
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_assignments'
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_delivery_assignments'


class DeliveryTracking(TimestampedModel):
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name='tracking_events')
    status = models.CharField(max_length=30)
    location = models.CharField(max_length=150, blank=True)
    remarks = models.TextField(blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = 'f2m_delivery_tracking'
        ordering = ['-created_at']
