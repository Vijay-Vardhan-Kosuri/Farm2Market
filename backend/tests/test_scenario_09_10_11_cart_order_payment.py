from decimal import Decimal
import pytest
from apps.inventory.models import Inventory
from apps.orders.models import Order
from apps.payments.models import PaymentTransaction

pytestmark = pytest.mark.django_db


def test_scenario_09_10_11_cart_order_inventory_and_idempotent_payment(
    auth_client, buyer_user, sample_product
):
    client = auth_client(buyer_user)

    # Add to cart
    add_res = client.post('/api/v1/cart/items/', {
        'product_id': sample_product.id,
        'quantity': 10,
    }, format='json')
    assert add_res.status_code == 201
    assert Decimal(add_res.data['subtotal_inr']) == Decimal('20000.00')

    # Place order -> reserves 10 quintals
    ord_res = client.post('/api/v1/orders/', {
        'shipping_address': {'city': 'Mumbai', 'state': 'MH', 'pincode': '400001'},
    }, format='json')
    assert ord_res.status_code == 201
    order_id = ord_res.data['id']
    inv = Inventory.objects.get(product=sample_product)
    assert inv.reserved_quantity == Decimal('10.00')
    assert inv.available_quantity == Decimal('90.00')

    # Initiate sandbox payment
    pay_res = client.post('/api/v1/payments/initiate/', {
        'order_id': order_id,
        'payment_method': 'UPI',
    }, format='json')
    assert pay_res.status_code == 201
    payment_id = pay_res.data['id']

    # Verify payment with idempotency key
    ver1 = client.post('/api/v1/payments/verify/', {
        'payment_id': payment_id,
        'idempotency_key': 'IDEM-TEST-001',
        'gateway_txn_id': 'SBX-TXN-1',
        'success': True,
    }, format='json')
    assert ver1.status_code == 200
    assert ver1.data['duplicate_callback'] is False
    assert ver1.data['payment']['status'] == 'SUCCESS'

    # Duplicate callback must NOT create duplicate transaction
    ver2 = client.post('/api/v1/payments/verify/', {
        'payment_id': payment_id,
        'idempotency_key': 'IDEM-TEST-001',
        'gateway_txn_id': 'SBX-TXN-1',
        'success': True,
    }, format='json')
    assert ver2.status_code == 200
    assert ver2.data['duplicate_callback'] is True
    assert PaymentTransaction.objects.filter(idempotency_key='IDEM-TEST-001').count() == 1

    # Inventory deducted, order confirmed
    inv.refresh_from_db()
    assert inv.total_quantity == Decimal('90.00')
    assert inv.reserved_quantity == Decimal('0.00')
    assert Order.objects.get(pk=order_id).status == Order.Status.CONFIRMED


def test_scenario_10_cancel_releases_reserved_stock_and_prevents_oversell(auth_client, buyer_user, sample_product):
    client = auth_client(buyer_user)
    client.post('/api/v1/cart/items/', {'product_id': sample_product.id, 'quantity': 20}, format='json')
    ord_res = client.post('/api/v1/orders/', {'shipping_address': {}}, format='json')
    order_id = ord_res.data['id']

    # Cancel order -> releases stock
    cancel_res = client.post(f'/api/v1/orders/{order_id}/cancel/', {'reason': 'Changed mind'}, format='json')
    assert cancel_res.status_code == 200
    inv = Inventory.objects.get(product=sample_product)
    assert inv.reserved_quantity == Decimal('0.00')
    assert inv.available_quantity == Decimal('100.00')

    # Attempt oversell (>100)
    client.post('/api/v1/cart/items/', {'product_id': sample_product.id, 'quantity': 500}, format='json')
    oversell_res = client.post('/api/v1/orders/', {'shipping_address': {}}, format='json')
    assert oversell_res.status_code == 400
