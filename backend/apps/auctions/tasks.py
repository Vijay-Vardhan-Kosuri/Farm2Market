from celery import shared_task
from django.utils import timezone

from .models import Auction
from .services import close_auction


@shared_task
def close_expired_auctions():
    now = timezone.now()
    expired_ids = list(
        Auction.objects.filter(status=Auction.Status.LIVE, end_time__lte=now).values_list('id', flat=True)
    )
    for aid in expired_ids:
        close_auction(auction_id=aid)
    return len(expired_ids)
