import pytest
from apps.audit.models import SecurityEvent
from apps.inventory.models import Inventory

pytestmark = pytest.mark.django_db


def test_scenario_24_25_rbac_denied_and_security_audited(
    auth_client, verified_farmer, second_verified_farmer, delivery_partner, finance_manager, sample_product, buyer_user
):
    inv = Inventory.objects.get(product=sample_product)

    # Farmer 2 tries to modify Farmer 1's inventory -> denied & logged
    f2_client = auth_client(second_verified_farmer.user)
    res_f2 = f2_client.post(f'/api/v1/inventory/{inv.id}/adjust/', {'quantity': 500}, format='json')
    assert res_f2.status_code in (403, 404)

    # Delivery partner tries to create product -> 403 & logged
    d_client = auth_client(delivery_partner)
    res_d = d_client.post('/api/v1/products/', {'name': 'Hack'}, format='json')
    assert res_d.status_code == 403

    # Finance manager tries to access Super Admin RBAC roles -> 403 & logged
    fin_client = auth_client(finance_manager)
    res_fin = fin_client.get('/api/v1/rbac/roles/')
    assert res_fin.status_code == 403

    # Buyer tries to view audit logs -> 403 & logged
    b_client = auth_client(buyer_user)
    res_b = b_client.get('/api/v1/audit/logs/')
    assert res_b.status_code == 403

    assert SecurityEvent.objects.filter(event_type='PERMISSION_DENIED').count() >= 3


def test_scenario_17_dispute_and_refund_workflow(auth_client, buyer_user, sample_product, support_agent):
    b_client = auth_client(buyer_user)
    b_client.post('/api/v1/cart/items/', {'product_id': sample_product.id, 'quantity': 2}, format='json')
    order_id = b_client.post('/api/v1/orders/', {'shipping_address': {}}, format='json').data['id']
    pay_id = b_client.post('/api/v1/payments/initiate/', {'order_id': order_id}, format='json').data['id']
    b_client.post('/api/v1/payments/verify/', {'payment_id': pay_id, 'idempotency_key': 'DSP-PAY-1', 'success': True}, format='json')

    dsp_res = b_client.post('/api/v1/disputes/', {
        'order': order_id,
        'dispute_type': 'DAMAGED_PRODUCE',
        'description': 'Half crate damaged in transit.',
        'claimed_refund_inr': '1000.00',
    }, format='json')
    assert dsp_res.status_code == 201
    dsp_id = dsp_res.data['id']

    s_client = auth_client(support_agent)
    res = s_client.post(f'/api/v1/disputes/{dsp_id}/resolve/', {
        'approve_refund': True,
        'resolution_notes': 'Verified damage photo.',
    }, format='json')
    assert res.status_code == 200
    assert res.data['status'] == 'RESOLVED_REFUND'
