from decimal import Decimal
import pytest
from apps.buyers.models import BuyerProfile
from apps.farmers.models import FarmerProfile, VerificationStatus
from apps.farms.models import FarmDetail

pytestmark = pytest.mark.django_db


def test_scenario_01_farmer_registration_and_verification(api_client, auth_client, agri_officer):
    reg_res = api_client.post('/api/v1/auth/register/', {
        'email': 'newfarmer@example.in',
        'password': 'StrongPassword@123',
        'full_name': 'Kisan Kumar',
        'phone': '9876543211',
        'role_code': 'FARMER',
        'state': 'MH',
        'city': 'Nashik',
    }, format='json')
    assert reg_res.status_code == 201
    token = reg_res.data['access']

    farmer_client = api_client
    farmer_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    prof_res = farmer_client.patch('/api/v1/farmers/profile/', {
        'farm_display_name': 'Kisan Green Acres',
        'experience_years': 8,
        'bank_name': 'State Bank of India',
        'bank_ifsc': 'SBIN0001234',
        'bank_account_number': '123456789012',
    }, format='json')
    assert prof_res.status_code == 200
    farmer_id = prof_res.data['id']
    assert prof_res.data['verification_status'] == VerificationStatus.PENDING

    farm_res = farmer_client.post('/api/v1/farms/', {
        'farm_name': 'Plot A',
        'state': 'MH',
        'district': 'Nashik',
        'total_acres': '10.50',
        'farming_method': 'ORGANIC',
    }, format='json')
    assert farm_res.status_code == 201
    assert FarmDetail.objects.filter(farmer_id=farmer_id).count() == 1

    # Agricultural Officer approves
    officer_client = auth_client(agri_officer)
    decide_res = officer_client.post(f'/api/v1/farmers/verification/{farmer_id}/decide/', {
        'decision': 'APPROVED',
        'reason': 'All land and KYC documents verified.',
    }, format='json')
    assert decide_res.status_code == 200
    assert decide_res.data['verification_status'] == 'APPROVED'
    assert FarmerProfile.objects.get(pk=farmer_id).is_verified is True


def test_scenario_02_buyer_business_registration_and_verification(api_client, auth_client, platform_admin):
    reg_res = api_client.post('/api/v1/auth/register/', {
        'email': 'bizretailer@example.in',
        'password': 'StrongPassword@123',
        'full_name': 'Anita Retail',
        'role_code': 'RETAILER',
        'state': 'KA',
        'city': 'Bengaluru',
    }, format='json')
    assert reg_res.status_code == 201
    token = reg_res.data['access']

    buyer_client = api_client
    buyer_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    prof_res = buyer_client.get('/api/v1/buyers/profile/')
    assert prof_res.status_code == 200
    buyer_id = prof_res.data['id']
    assert prof_res.data['buyer_category'] == 'RETAILER'

    biz_res = buyer_client.patch('/api/v1/buyers/business/', {
        'business_name': 'GreenKart Retail LLP',
        'gstin': '29ABCDE1234F1Z5',
        'contact_person': 'Anita Retail',
    }, format='json')
    assert biz_res.status_code == 200

    admin_client = auth_client(platform_admin)
    decide_res = admin_client.post(f'/api/v1/buyers/verification/{buyer_id}/decide/', {
        'decision': 'APPROVED',
        'reason': 'GSTIN verified',
    }, format='json')
    assert decide_res.status_code == 200
    assert BuyerProfile.objects.get(pk=buyer_id).verification_status == VerificationStatus.APPROVED
