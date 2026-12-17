from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel


class Notification(TimestampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=180)
    message = models.TextField()
    category = models.CharField(max_length=40, default='GENERAL', db_index=True)
    reference_id = models.CharField(max_length=80, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)

    class Meta:
        db_table = 'f2m_notifications'
        ordering = ['-created_at']


class NotificationPreference(TimestampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notification_preferences'
    )
    email_enabled = models.BooleanField(default=True)
    in_app_enabled = models.BooleanField(default=True)
    bid_alerts = models.BooleanField(default=True)
    auction_alerts = models.BooleanField(default=True)
    order_updates = models.BooleanField(default=True)
    payment_updates = models.BooleanField(default=True)
    shipment_updates = models.BooleanField(default=True)

    class Meta:
        db_table = 'f2m_notification_preferences'
