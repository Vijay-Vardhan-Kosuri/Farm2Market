import os
from datetime import date, timedelta
from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient
from apps.auctions.models import Auction
from apps.buyers.models import BusinessProfile, BuyerProfile
from apps.core.constants import DEFAULT_CATEGORIES
from apps.farmers.models import FarmerProfile, VerificationStatus
from apps.farms.models import FarmDetail
from apps.inventory.services import add_stock
from apps.products.models import Category, Product, ProductListing
from apps.rbac.models import Role, RoleCode, UserRole
from apps.rbac.services import seed_rbac
from apps.settlements.models import CommissionConfig

User = get_user_model()


@pytest.fixture
def rbac_seeded(db):
    seed_rbac()
    CommissionConfig.objects.get_or_create(
        name='Standard Platform Commission',
        defaults={'rate_percent': Decimal('3.50'), 'is_active': True},
    )
    return True


@pytest.fixture
def make_user(rbac_seeded):
    def _create(email: str, role_code: str, full_name: str = 'Test User', is_superuser: bool = False, **kwargs):
        user = User.objects.create_user(
            email=email,
            password='Password@123',
            full_name=full_name,
            is_email_verified=True,
            is_superuser=is_superuser,
            is_staff=is_superuser,
            state=kwargs.get('state', 'MH'),
            city=kwargs.get('city', 'Pune'),
        )
        role = Role.objects.get(code=role_code)
        UserRole.objects.get_or_create(user=user, role=role, defaults={'is_active': True})
        return user
    return _create


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client):
    def _auth(user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client
    return _auth


@pytest.fixture
def super_admin(make_user):
    return make_user('super@test.in', RoleCode.SUPER_ADMIN, 'Super Admin', is_superuser=True)


@pytest.fixture
def platform_admin(make_user):
    return make_user('admin@test.in', RoleCode.PLATFORM_ADMIN, 'Platform Admin')


@pytest.fixture
def agri_officer(make_user):
    return make_user('officer@test.in', RoleCode.AGRICULTURAL_OFFICER, 'Agri Officer')


@pytest.fixture
def quality_inspector(make_user):
    return make_user('inspector@test.in', RoleCode.QUALITY_INSPECTOR, 'Quality Inspector')


@pytest.fixture
def logistics_manager(make_user):
    return make_user('logistics@test.in', RoleCode.LOGISTICS_MANAGER, 'Logistics Manager')


@pytest.fixture
def delivery_partner(make_user):
    return make_user('delivery@test.in', RoleCode.DELIVERY_PARTNER, 'Delivery Partner')


@pytest.fixture
def support_agent(make_user):
    return make_user('support@test.in', RoleCode.CUSTOMER_SUPPORT, 'Support Agent')


@pytest.fixture
def finance_manager(make_user):
    return make_user('finance@test.in', RoleCode.FINANCE_MANAGER, 'Finance Manager')


@pytest.fixture
def farmer_user(make_user):
    return make_user('farmer@test.in', RoleCode.FARMER, 'Ramesh Farmer', state='MH', city='Nashik')


@pytest.fixture
def second_farmer_user(make_user):
    return make_user('farmer2@test.in', RoleCode.FARMER, 'Suresh Farmer', state='PB', city='Ludhiana')


@pytest.fixture
def buyer_user(make_user):
    return make_user('buyer@test.in', RoleCode.INDIVIDUAL_BUYER, 'Kavita Buyer', state='MH', city='Mumbai')


@pytest.fixture
def retailer_user(make_user):
    return make_user('retailer@test.in', RoleCode.RETAILER, 'Amit Retailer', state='DL', city='New Delhi')


@pytest.fixture
def wholesaler_user(make_user):
    return make_user('wholesaler@test.in', RoleCode.WHOLESALER, 'Deepak Wholesaler', state='GJ', city='Surat')


@pytest.fixture
def verified_farmer(farmer_user, agri_officer):
    fp = FarmerProfile.objects.create(
        user=farmer_user,
        farm_display_name='Sahyadri Test Farms',
        experience_years=10,
        verification_status=VerificationStatus.APPROVED,
        verified_by=agri_officer,
        verified_at=timezone.now(),
    )
    FarmDetail.objects.create(
        farmer=fp, farm_name='Main Plot', state='MH', district='Nashik', total_acres=Decimal('12.00')
    )
    return fp


@pytest.fixture
def second_verified_farmer(second_farmer_user, agri_officer):
    return FarmerProfile.objects.create(
        user=second_farmer_user,
        farm_display_name='Punjab Heritage Farms',
        verification_status=VerificationStatus.APPROVED,
        verified_by=agri_officer,
        verified_at=timezone.now(),
    )


@pytest.fixture
def verified_retailer(retailer_user, platform_admin):
    bp = BuyerProfile.objects.create(
        user=retailer_user,
        buyer_category=BuyerProfile.BuyerCategory.RETAILER,
        verification_status=VerificationStatus.APPROVED,
        verified_by=platform_admin,
        verified_at=timezone.now(),
    )
    BusinessProfile.objects.create(buyer=bp, business_name='FreshBasket Retail')
    return bp


@pytest.fixture
def sample_category(db):
    slug, name, desc = DEFAULT_CATEGORIES[2]  # Vegetables
    cat, _ = Category.objects.get_or_create(slug=slug, defaults={'name': name, 'description': desc})
    return cat


@pytest.fixture
def sample_product(verified_farmer, sample_category, platform_admin):
    p = Product.objects.create(
        farmer=verified_farmer,
        category=sample_category,
        name='Nashik Red Onions',
        slug='nashik-red-onions-test',
        variety='Garva',
        description='Fresh red onions direct from Nashik.',
        unit='quintal',
        price_inr=Decimal('2000.00'),
        minimum_order_quantity=Decimal('1.00'),
        harvest_date=date.today() - timedelta(days=2),
        quality_grade='A',
        origin_state='MH',
        origin_district='Nashik',
        is_organic=False,
        is_negotiable=True,
        approval_status=Product.ApprovalStatus.APPROVED,
        approved_by=platform_admin,
        approved_at=timezone.now(),
    )
    ProductListing.objects.create(product=p)
    add_stock(product=p, quantity=Decimal('100.00'), actor=verified_farmer.user, notes='Test stock')
    return p


@pytest.fixture
def live_auction(verified_farmer, sample_product):
    now = timezone.now()
    return Auction.objects.create(
        farmer=verified_farmer,
        product=sample_product,
        title='Live Onion Lot Auction',
        quantity=Decimal('10.00'),
        unit='quintal',
        starting_price_inr=Decimal('1800.00'),
        minimum_increment_inr=Decimal('100.00'),
        start_time=now - timedelta(minutes=30),
        end_time=now + timedelta(hours=2),
        status=Auction.Status.LIVE,
    )
