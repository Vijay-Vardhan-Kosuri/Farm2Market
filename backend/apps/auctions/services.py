from decimal import Decimal

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.notifications.services import create_notification
from apps.orders.services import create_order_from_agreement

from .models import Auction, AuctionBid, AuctionParticipant


@transaction.atomic
def place_auction_bid(*, auction_id: int, bidder, amount_inr: Decimal):
    """
    Place a bid on a live auction with row-level locking (`select_for_update`)
    to prevent race conditions, late bids, and invalid increments.
    """
    auction = Auction.objects.select_for_update().select_related('farmer__user', 'product').get(pk=auction_id)
    now = timezone.now()

    if auction.farmer.user == bidder:
        raise ValidationError('Farmers cannot bid on their own auction.')
    if auction.status != Auction.Status.LIVE:
        raise ValidationError('This auction is not currently live.')
    if now < auction.start_time:
        raise ValidationError('This auction has not started yet.')
    if now > auction.end_time:
        raise ValidationError('Auction has ended. Late bids are not permitted.')

    if auction.current_highest_bid_inr is None:
        min_required = auction.starting_price_inr
    else:
        min_required = auction.current_highest_bid_inr + auction.minimum_increment_inr

    if amount_inr < min_required:
        raise ValidationError(f'Bid must be at least ₹{min_required}.')

    previous_winner = auction.current_winner

    AuctionParticipant.objects.get_or_create(auction=auction, buyer=bidder)
    AuctionBid.objects.filter(auction=auction, is_winning=True).update(is_winning=False)
    bid = AuctionBid.objects.create(
        auction=auction,
        bidder=bidder,
        amount_inr=amount_inr,
        is_winning=True,
    )
    auction.current_highest_bid_inr = amount_inr
    auction.current_winner = bidder
    auction.save(update_fields=['current_highest_bid_inr', 'current_winner', 'updated_at'])

    if previous_winner and previous_winner != bidder:
        create_notification(
            user=previous_winner,
            title='You Have Been Outbid',
            message=f'Someone bid ₹{amount_inr} on "{auction.title}". Place a higher bid before it closes.',
            category='AUCTION',
            reference_id=str(auction.id),
        )

    _broadcast_auction_event(auction, bid)
    return auction, bid


@transaction.atomic
def close_auction(*, auction_id: int):
    """
    Idempotently close an auction, determine the winner, reserve inventory,
    and generate the winning order record.
    """
    auction = Auction.objects.select_for_update().select_related('product', 'farmer__user', 'current_winner').get(
        pk=auction_id
    )
    if auction.status == Auction.Status.CLOSED:
        return auction, None

    auction.status = Auction.Status.CLOSED
    order = None
    if auction.current_winner and auction.current_highest_bid_inr:
        # Total lot price or per-unit price: auction.current_highest_bid_inr is per unit
        order = create_order_from_agreement(
            buyer=auction.current_winner,
            product=auction.product,
            quantity=auction.quantity,
            unit_price_inr=auction.current_highest_bid_inr,
            source_type='AUCTION',
            source_id=str(auction.id),
        )
        auction.winning_order_id = order.id
        create_notification(
            user=auction.current_winner,
            title='Auction Won!',
            message=f'Congratulations! You won "{auction.title}" at ₹{auction.current_highest_bid_inr}/{auction.unit}. Order #{order.order_number} created.',
            category='AUCTION',
            reference_id=str(order.id),
        )
        create_notification(
            user=auction.farmer.user,
            title='Auction Closed with Winner',
            message=f'Your auction "{auction.title}" closed at ₹{auction.current_highest_bid_inr}/{auction.unit}. Order #{order.order_number} created.',
            category='AUCTION',
            reference_id=str(order.id),
        )
    else:
        create_notification(
            user=auction.farmer.user,
            title='Auction Closed Without Bids',
            message=f'Your auction "{auction.title}" ended with no bids.',
            category='AUCTION',
            reference_id=str(auction.id),
        )

    auction.save(update_fields=['status', 'winning_order_id', 'updated_at'])
    return auction, order


from django.conf import settings


def _broadcast_auction_event(auction: Auction, bid: AuctionBid):
    if not getattr(settings, 'ENABLE_REALTIME_BROADCAST', True):
        return
    try:
        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                f'auction_{auction.id}',
                {
                    'type': 'auction_bid_update',
                    'payload': {
                        'auction_id': auction.id,
                        'highest_bid_inr': str(auction.current_highest_bid_inr),
                        'bidder_name': bid.bidder.full_name,
                        'bid_id': bid.id,
                        'created_at': bid.created_at.isoformat(),
                    },
                },
            )
    except Exception:
        pass
