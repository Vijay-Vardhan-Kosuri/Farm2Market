from celery import shared_task
from django.utils import timezone

from .models import Bid


@shared_task
def expire_stale_bids():
    now = timezone.now()
    return Bid.objects.filter(
        status__in=[Bid.Status.PENDING, Bid.Status.COUNTERED],
        expires_at__isnull=False,
        expires_at__lt=now,
    ).update(status=Bid.Status.EXPIRED)
