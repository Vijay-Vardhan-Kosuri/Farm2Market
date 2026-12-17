from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.constants import MEASUREMENT_UNITS
from apps.core.models import TimestampedModel
from apps.core.validators import validate_positive_decimal
from apps.farmers.models import FarmerProfile
from apps.products.models import Product


class Auction(TimestampedModel):
    """Competitive time-bound agricultural auction with atomic winner determination."""

    class Status(models.TextChoices):
        SCHEDULED = 'SCHEDULED', 'Scheduled'
        LIVE = 'LIVE', 'Live'
        CLOSED = 'CLOSED', 'Closed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='auctions')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='auctions')
    title = models.CharField(max_length=180)
    quantity = models.DecimalField(max_digits=12, decimal_places=2, validators=[validate_positive_decimal])
    unit = models.CharField(max_length=20, choices=MEASUREMENT_UNITS, default='quintal')
    starting_price_inr = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[validate_positive_decimal]
    )
    minimum_increment_inr = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal('50.00'), validators=[validate_positive_decimal]
    )
    current_highest_bid_inr = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    current_winner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='leading_auctions',
    )
    start_time = models.DateTimeField(db_index=True)
    end_time = models.DateTimeField(db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.LIVE, db_index=True)
    winning_order_id = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'f2m_auctions'
        ordering = ['-start_time']


class AuctionParticipant(TimestampedModel):
    auction = models.ForeignKey(Auction, on_delete=models.CASCADE, related_name='participants')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='auction_participations')

    class Meta:
        db_table = 'f2m_auction_participants'
        unique_together = ('auction', 'buyer')


class AuctionBid(TimestampedModel):
    auction = models.ForeignKey(Auction, on_delete=models.CASCADE, related_name='bids')
    bidder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='auction_bids')
    amount_inr = models.DecimalField(max_digits=12, decimal_places=2, validators=[validate_positive_decimal])
    is_winning = models.BooleanField(default=False)

    class Meta:
        db_table = 'f2m_auction_bids'
        ordering = ['-amount_inr', '-created_at']
