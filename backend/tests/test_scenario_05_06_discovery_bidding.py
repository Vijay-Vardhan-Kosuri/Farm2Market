from decimal import Decimal
import pytest
from apps.orders.models import Order

pytestmark = pytest.mark.django_db


def test_scenario_05_marketplace_discovery(api_client, sample_product):
    res = api_client.get('/api/v1/products/?search=Onion&state=MH&quality_grade=A')
    assert res.status_code == 200
    assert res.data['count'] == 1
    assert res.data['results'][0]['name'] == sample_product.name


def test_scenario_06_direct_bid_counter_and_confirm(auth_client, buyer_user, verified_farmer, sample_product):
    b_client = auth_client(buyer_user)
    f_client = auth_client(verified_farmer.user)

    # Buyer submits bid
    bid_res = b_client.post('/api/v1/bids/', {
        'product': sample_product.id,
        'requested_quantity': '5',
        'proposed_price_inr': '1800.00',
        'buyer_notes': 'Bulk purchase',
    }, format='json')
    assert bid_res.status_code == 201
    bid_id = bid_res.data['id']

    # Farmer sends counter-offer
    cnt_res = f_client.post(f'/api/v1/bids/{bid_id}/counter/', {
        'counter_price_inr': '1920.00',
        'notes': 'Best price including loading',
    }, format='json')
    assert cnt_res.status_code == 200
    assert cnt_res.data['status'] == 'COUNTERED'

    # Buyer confirms counter -> creates Order
    cfm_res = b_client.post(f'/api/v1/bids/{bid_id}/confirm-counter/')
    assert cfm_res.status_code == 200
    order = Order.objects.get(pk=cfm_res.data['order_id'])
    assert order.subtotal_inr == Decimal('9600.00')
    assert order.source_type == 'BID'
