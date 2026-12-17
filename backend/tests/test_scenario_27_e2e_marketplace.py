import pytest
from apps.orders.models import Order
from apps.settlements.models import Settlement

pytestmark = pytest.mark.django_db


def test_scenario_27_full_end_to_end_marketplace_workflow(
    api_client,
    auth_client,
    agri_officer,
    quality_inspector,
    platform_admin,
    logistics_manager,
    delivery_partner,
    finance_manager,
    retailer_user,
    sample_category,
):
    # 1. Farmer registers & gets verified
    f_reg = api_client.post('/api/v1/auth/register/', {
        'email': 'e2efarmer@farm2market.in',
        'password': 'Password@123',
        'full_name': 'E2E Farmer',
        'role_code': 'FARMER',
        'state': 'MH',
        'city': 'Pune',
    }, format='json')
    assert f_reg.status_code == 201
    f_client = api_client
    f_client.credentials(HTTP_AUTHORIZATION=f"Bearer {f_reg.data['access']}")
    farmer_id = f_client.patch('/api/v1/farmers/profile/', {'farm_display_name': 'E2E Farms'}, format='json').data['id']
    auth_client(agri_officer).post(f'/api/v1/farmers/verification/{farmer_id}/decide/', {'decision': 'APPROVED'}, format='json')

    # 2. Farmer lists product -> Quality inspection -> Admin approval
    prod_id = f_client.post('/api/v1/products/', {
        'category': sample_category.id,
        'name': 'E2E Fresh Onions',
        'description': 'End to end test lot',
        'unit': 'quintal',
        'price_inr': '2500.00',
        'minimum_order_quantity': '1',
        'initial_stock': '50',
        'origin_state': 'MH',
        'origin_district': 'Pune',
    }, format='json').data['id']
    insp_id = f_client.post('/api/v1/quality/inspections/', {'product': prod_id}, format='json').data['id']
    auth_client(quality_inspector).post(f'/api/v1/quality/inspections/{insp_id}/submit-report/', {
        'assigned_grade': 'A_PLUS', 'remarks': 'Excellent', 'passed': True,
    }, format='json')
    auth_client(platform_admin).post(f'/api/v1/products/{prod_id}/approve/')

    # 3. Retailer discovers, bids, farmer accepts -> Order created
    r_client = auth_client(retailer_user)
    bid_id = r_client.post('/api/v1/bids/', {
        'product': prod_id, 'requested_quantity': '4', 'proposed_price_inr': '2400.00',
    }, format='json').data['id']
    acc_res = f_client.post(f'/api/v1/bids/{bid_id}/accept/')
    assert acc_res.status_code == 200
    order_id = acc_res.data['order_id']

    # 4. Retailer pays (idempotent sandbox)
    pay_id = r_client.post('/api/v1/payments/initiate/', {'order_id': order_id}, format='json').data['id']
    r_client.post('/api/v1/payments/verify/', {'payment_id': pay_id, 'idempotency_key': 'E2E-PAY-1', 'success': True}, format='json')

    # 5. Logistics assigns -> Delivery completes -> Buyer confirms -> Settlement paid
    ship_id = auth_client(logistics_manager).post('/api/v1/shipments/', {'order': order_id}, format='json').data['id']
    auth_client(logistics_manager).post(f'/api/v1/shipments/{ship_id}/assign/', {'delivery_partner_id': delivery_partner.id}, format='json')
    auth_client(delivery_partner).post(f'/api/v1/shipments/{ship_id}/update-status/', {'status': 'DELIVERED', 'location': 'Delhi'}, format='json')
    r_client.post(f'/api/v1/orders/{order_id}/confirm-receipt/')

    assert Order.objects.get(pk=order_id).status == Order.Status.COMPLETED
    settlement = Settlement.objects.get(order_id=order_id)
    assert auth_client(finance_manager).post(f'/api/v1/settlements/{settlement.id}/payout/', {'payout_utr': 'E2E-UTR'}).status_code == 200
