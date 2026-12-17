from decimal import Decimal
import pytest
from apps.orders.models import Order
from apps.settlements.models import Settlement

pytestmark = pytest.mark.django_db


def test_scenario_12_to_16_fulfilment_logistics_delivery_settlement_and_review(
    auth_client, buyer_user, verified_farmer, sample_product, logistics_manager, delivery_partner, finance_manager
):
    b_client = auth_client(buyer_user)
    f_client = auth_client(verified_farmer.user)
    l_client = auth_client(logistics_manager)
    d_client = auth_client(delivery_partner)
    fin_client = auth_client(finance_manager)

    # Order + pay
    b_client.post('/api/v1/cart/items/', {'product_id': sample_product.id, 'quantity': 10}, format='json')
    order_id = b_client.post('/api/v1/orders/', {'shipping_address': {'city': 'Mumbai'}}, format='json').data['id']
    pay_id = b_client.post('/api/v1/payments/initiate/', {'order_id': order_id}, format='json').data['id']
    b_client.post('/api/v1/payments/verify/', {'payment_id': pay_id, 'idempotency_key': 'K-L-1', 'success': True}, format='json')

    # Farmer packs order
    assert f_client.post(f'/api/v1/orders/{order_id}/fulfilment/', {'status': 'PACKING'}, format='json').status_code == 200
    assert f_client.post(f'/api/v1/orders/{order_id}/fulfilment/', {'status': 'READY_FOR_PICKUP'}, format='json').status_code == 200

    # Logistics creates & assigns shipment
    ship_res = l_client.post('/api/v1/shipments/', {
        'order': order_id,
        'vehicle_number': 'MH-15-TR-9988',
        'transporter_name': 'AgroFreight',
    }, format='json')
    assert ship_res.status_code == 201
    ship_id = ship_res.data['id']
    assert l_client.post(f'/api/v1/shipments/{ship_id}/assign/', {'delivery_partner_id': delivery_partner.id}, format='json').status_code == 200

    # Delivery partner marks delivered
    del_res = d_client.post(f'/api/v1/shipments/{ship_id}/update-status/', {
        'status': 'DELIVERED',
        'location': 'Mumbai Hub',
        'recipient_signature_name': 'Kavita Buyer',
    }, format='json')
    assert del_res.status_code == 200

    # Buyer confirms receipt -> creates Settlement automatically
    cfm_res = b_client.post(f'/api/v1/orders/{order_id}/confirm-receipt/')
    assert cfm_res.status_code == 200
    assert Order.objects.get(pk=order_id).status == Order.Status.COMPLETED
    settlement = Settlement.objects.get(order_id=order_id, farmer=verified_farmer)
    assert settlement.gross_amount_inr == Decimal('20000.00')
    assert settlement.commission_amount_inr == Decimal('700.00')
    assert settlement.net_payable_inr == Decimal('19300.00')

    # Finance Manager pays out settlement
    pay_settle = fin_client.post(f'/api/v1/settlements/{settlement.id}/payout/', {'payout_utr': 'UTR123456'}, format='json')
    assert pay_settle.status_code == 200
    assert pay_settle.data['status'] == 'SETTLED'

    # Buyer submits verified review -> updates farmer reputation
    rev_res = b_client.post('/api/v1/reviews/', {
        'order': order_id,
        'farmer': verified_farmer.id,
        'product': sample_product.id,
        'farmer_rating': 5,
        'product_rating': 5,
        'delivery_rating': 4,
        'comment': 'Very fresh produce!',
    }, format='json')
    assert rev_res.status_code == 201
    verified_farmer.refresh_from_db()
    assert verified_farmer.rating_avg == Decimal('5.00')
