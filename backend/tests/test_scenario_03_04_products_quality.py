from decimal import Decimal
import pytest
from apps.products.models import Product

pytestmark = pytest.mark.django_db


def test_scenario_03_04_product_listing_quality_inspection_and_approval(
    auth_client, verified_farmer, sample_category, quality_inspector, platform_admin
):
    f_client = auth_client(verified_farmer.user)
    prod_res = f_client.post('/api/v1/products/', {
        'category': sample_category.id,
        'name': 'Organic Roma Tomatoes',
        'variety': 'Hybrid Red',
        'description': 'Farm fresh organic tomatoes.',
        'unit': 'crate',
        'price_inr': '650.00',
        'minimum_order_quantity': '2',
        'initial_stock': '80',
        'quality_grade': 'A',
        'origin_state': 'MH',
        'origin_district': 'Nashik',
        'is_organic': True,
    }, format='json')
    assert prod_res.status_code == 201
    product_id = prod_res.data['id']
    assert Decimal(prod_res.data['available_quantity']) == Decimal('80.00')

    # Request quality inspection
    insp_res = f_client.post('/api/v1/quality/inspections/', {
        'product': product_id,
        'notes': 'Please inspect moisture and residue.',
    }, format='json')
    assert insp_res.status_code == 201
    insp_id = insp_res.data['id']

    # Quality Inspector submits report
    qi_client = auth_client(quality_inspector)
    rep_res = qi_client.post(f'/api/v1/quality/inspections/{insp_id}/submit-report/', {
        'assigned_grade': 'A_PLUS',
        'moisture_percent': '10.50',
        'purity_percent': '99.10',
        'pesticide_residue_clear': True,
        'remarks': 'Premium export grade.',
        'passed': True,
    }, format='json')
    assert rep_res.status_code == 201
    assert rep_res.data['status'] == 'PASSED'
    assert rep_res.data['report']['assigned_grade'] == 'A_PLUS'

    # Platform Admin approves listing
    admin_client = auth_client(platform_admin)
    app_res = admin_client.post(f'/api/v1/products/{product_id}/approve/')
    assert app_res.status_code == 200
    assert Product.objects.get(pk=product_id).approval_status == Product.ApprovalStatus.APPROVED
    assert Product.objects.get(pk=product_id).quality_grade == 'A_PLUS'
