from decimal import Decimal
from datetime import timedelta
import pytest
from django.utils import timezone
from apps.auctions.models import Auction
from apps.auctions.services import close_auction
from apps.orders.models import Order

pytestmark = pytest.mark.django_db


def test_scenario_07_competitive_auction_and_winner_order(
    auth_client, live_auction, retailer_user, wholesaler_user, verified_farmer
):
    r_client = auth_client(retailer_user)
    w_client = auth_client(wholesaler_user)
    f_client = auth_client(verified_farmer.user)

    # First bid at starting price
    res1 = r_client.post(f'/api/v1/auctions/{live_auction.id}/bids/', {'amount_inr': '1800.00'}, format='json')
    assert res1.status_code == 201

    # Invalid bid below increment
    res_low = w_client.post(f'/api/v1/auctions/{live_auction.id}/bids/', {'amount_inr': '1850.00'}, format='json')
    assert res_low.status_code == 400

    # Valid higher bid
    res2 = w_client.post(f'/api/v1/auctions/{live_auction.id}/bids/', {'amount_inr': '1950.00'}, format='json')
    assert res2.status_code == 201

    # Farmer closes auction -> generates winning order
    close_res = f_client.post(f'/api/v1/auctions/{live_auction.id}/close/')
    assert close_res.status_code == 200
    assert close_res.data['order_id'] is not None
    order = Order.objects.get(pk=close_res.data['order_id'])
    assert order.buyer == wholesaler_user
    assert order.source_type == 'AUCTION'

    # Idempotent re-close must NOT create duplicate order
    _, dup_order = close_auction(auction_id=live_auction.id)
    assert dup_order is None


def test_scenario_26_late_auction_bid_rejected(auth_client, live_auction, retailer_user):
    live_auction.end_time = timezone.now() - timedelta(minutes=5)
    live_auction.save()
    r_client = auth_client(retailer_user)
    res = r_client.post(f'/api/v1/auctions/{live_auction.id}/bids/', {'amount_inr': '2000.00'}, format='json')
    assert res.status_code == 400
