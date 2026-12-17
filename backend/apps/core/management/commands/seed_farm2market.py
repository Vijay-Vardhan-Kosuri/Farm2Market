from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.auctions.models import Auction, AuctionBid, AuctionParticipant
from apps.bidding.models import Bid, BidHistory, ProcurementRequest
from apps.buyers.models import BusinessAddress, BusinessProfile, BuyerProfile
from apps.core.constants import DEFAULT_CATEGORIES
from apps.farmers.models import FarmerProfile, VerificationStatus
from apps.farms.models import CropHistory, FarmDetail
from apps.inventory.models import HarvestBatch
from apps.inventory.services import add_stock
from apps.logistics.models import DeliveryAssignment, DeliveryTracking, Shipment
from apps.notifications.models import Notification
from apps.orders.models import Invoice, Order, OrderItem
from apps.payments.models import Payment, PaymentTransaction
from apps.products.models import Category, Product, ProductListing
from apps.quality.models import QualityInspection, QualityReport
from apps.rbac.models import Role, RoleCode, UserRole
from apps.rbac.services import seed_rbac
from apps.reviews.models import Review
from apps.settlements.models import CommissionConfig, Settlement
from apps.support.models import SupportTicket

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed Farm2Market with all 14 RBAC roles and realistic Indian agricultural demo data.'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Seeding RBAC roles and permissions...')
        seed_rbac()

        CommissionConfig.objects.get_or_create(
            name='Standard Platform Commission',
            defaults={'rate_percent': Decimal('3.50'), 'is_active': True},
        )

        # Create demo users for all 14 roles
        role_users_spec = [
            ('superadmin@farm2market.in', 'Rajesh Deshmukh', RoleCode.SUPER_ADMIN, 'MH', 'Pune', True),
            ('admin@farm2market.in', 'Priya Nair', RoleCode.PLATFORM_ADMIN, 'KA', 'Bengaluru', False),
            ('officer@farm2market.in', 'Dr. Arvind Kulkarni', RoleCode.AGRICULTURAL_OFFICER, 'MH', 'Nashik', False),
            ('inspector@farm2market.in', 'Meena Subramanian', RoleCode.QUALITY_INSPECTOR, 'TN', 'Coimbatore', False),
            ('logistics@farm2market.in', 'Vikram Rathore', RoleCode.LOGISTICS_MANAGER, 'GJ', 'Ahmedabad', False),
            ('delivery@farm2market.in', 'Suresh Yadav', RoleCode.DELIVERY_PARTNER, 'MH', 'Mumbai', False),
            ('support@farm2market.in', 'Ananya Chatterjee', RoleCode.CUSTOMER_SUPPORT, 'WB', 'Kolkata', False),
            ('finance@farm2market.in', 'Sanjay Agarwal', RoleCode.FINANCE_MANAGER, 'DL', 'New Delhi', False),
            ('farmer.mh@farm2market.in', 'Ramesh Patil', RoleCode.FARMER, 'MH', 'Nashik', False),
            ('farmer.pb@farm2market.in', 'Harpreet Singh Gill', RoleCode.FARMER, 'PB', 'Ludhiana', False),
            ('farmer.ap@farm2market.in', 'Venkat Rao Reddy', RoleCode.FARMER, 'AP', 'Guntur', False),
            ('farmer.ka@farm2market.in', 'Mahesh Gowda', RoleCode.FARMER, 'KA', 'Mysuru', False),
            ('farmer.gj@farm2market.in', 'Bhavesh Patel', RoleCode.FARMER, 'GJ', 'Junagadh', False),
            ('buyer@farm2market.in', 'Kavita Sharma', RoleCode.INDIVIDUAL_BUYER, 'MH', 'Mumbai', False),
            ('retailer@farm2market.in', 'Amit Verma', RoleCode.RETAILER, 'DL', 'New Delhi', False),
            ('wholesaler@farm2market.in', 'Deepak Jain', RoleCode.WHOLESALER, 'GJ', 'Surat', False),
            ('distributor@farm2market.in', 'Kiran Joshi', RoleCode.DISTRIBUTOR, 'KA', 'Bengaluru', False),
            ('restaurant@farm2market.in', 'Neha Kapoor', RoleCode.RESTAURANT, 'MH', 'Pune', False),
        ]

        users = {}
        for email, name, role_code, state, city, is_super in role_users_spec:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'full_name': name,
                    'state': state,
                    'city': city,
                    'is_email_verified': True,
                    'is_staff': is_super,
                    'is_superuser': is_super,
                },
            )
            if created:
                user.set_password('Password@123')
                user.save()
            elif not user.check_password('Password@123') or not user.is_active or user.account_status != User.AccountStatus.ACTIVE:
                user.is_active = True
                user.account_status = User.AccountStatus.ACTIVE
                user.is_email_verified = True
                user.set_password('Password@123')
                user.save()
            role = Role.objects.get(code=role_code)
            UserRole.objects.get_or_create(user=user, role=role, defaults={'is_active': True})
            users[email] = user

        # Farmers & Farms
        farmer_specs = [
            ('farmer.mh@farm2market.in', 'Sahyadri Organic Farms', 'MH', 'Nashik', 'Niphad', 18.5, 'ORGANIC', 'DRIP'),
            ('farmer.pb@farm2market.in', 'Gill Heritage Agro', 'PB', 'Ludhiana', 'Jagraon', 32.0, 'CONVENTIONAL', 'CANAL'),
            ('farmer.ap@farm2market.in', 'Deccan Spice Estates', 'AP', 'Guntur', 'Tenali', 14.0, 'INTEGRATED', 'DRIP'),
            ('farmer.ka@farm2market.in', 'Kaveri Natural Farms', 'KA', 'Mysuru', 'Nanjangud', 11.5, 'NATURAL', 'SPRINKLER'),
            ('farmer.gj@farm2market.in', 'Saurashtra Green Fields', 'GJ', 'Junagadh', 'Talala', 22.0, 'ORGANIC', 'DRIP'),
        ]
        farmers = {}
        farms = {}
        for email, farm_name, state, dist, taluka, acres, method, irr in farmer_specs:
            user = users[email]
            fp, _ = FarmerProfile.objects.get_or_create(
                user=user,
                defaults={
                    'farm_display_name': farm_name,
                    'bio': f'Multi-generational {method.lower()} farm in {dist}, {state}.',
                    'experience_years': 12,
                    'verification_status': VerificationStatus.APPROVED,
                    'verified_by': users['officer@farm2market.in'],
                    'verified_at': timezone.now(),
                    'rating_avg': Decimal('4.70'),
                    'total_reviews': 14,
                    'reputation_score': Decimal('94.00'),
                    'bank_name': 'State Bank of India',
                    'bank_ifsc': 'SBIN0001234',
                },
            )
            farm, _ = FarmDetail.objects.get_or_create(
                farmer=fp,
                farm_name=farm_name,
                defaults={
                    'state': state,
                    'district': dist,
                    'taluka': taluka,
                    'total_acres': Decimal(str(acres)),
                    'irrigated_acres': Decimal(str(acres - 2)),
                    'irrigation_type': irr,
                    'farming_method': method,
                    'is_primary': True,
                },
            )
            CropHistory.objects.get_or_create(
                farm=farm,
                crop_name='Seasonal Rotation Crop',
                season='KHARIF',
                year=2025,
                defaults={'yield_quantity': Decimal('140.00'), 'yield_unit': 'quintal'},
            )
            farmers[email] = fp
            farms[email] = farm

        # Buyer Profiles
        buyer_specs = [
            ('buyer@farm2market.in', BuyerProfile.BuyerCategory.INDIVIDUAL, None),
            ('retailer@farm2market.in', BuyerProfile.BuyerCategory.RETAILER, 'FreshBasket Retail Pvt Ltd'),
            ('wholesaler@farm2market.in', BuyerProfile.BuyerCategory.WHOLESALER, 'Gujarat Agro Wholesale Mart'),
            ('distributor@farm2market.in', BuyerProfile.BuyerCategory.DISTRIBUTOR, 'Deccan Fresh Logistics'),
            ('restaurant@farm2market.in', BuyerProfile.BuyerCategory.RESTAURANT, 'Spice Route Kitchens'),
        ]
        for email, cat, biz_name in buyer_specs:
            bp, _ = BuyerProfile.objects.get_or_create(
                user=users[email],
                defaults={
                    'buyer_category': cat,
                    'verification_status': VerificationStatus.APPROVED,
                    'verified_by': users['admin@farm2market.in'],
                    'verified_at': timezone.now(),
                },
            )
            if biz_name:
                BusinessProfile.objects.get_or_create(
                    buyer=bp,
                    defaults={
                        'business_name': biz_name,
                        'contact_person': users[email].full_name,
                        'annual_procurement_inr': Decimal('2500000.00'),
                    },
                )
            BusinessAddress.objects.get_or_create(
                buyer=bp,
                label='Primary Warehouse',
                defaults={
                    'recipient_name': users[email].full_name,
                    'phone': '9876543210',
                    'address_line1': 'APMC Market Yard Road',
                    'city': users[email].city,
                    'state': users[email].state,
                    'pincode': '400001',
                    'is_default': True,
                },
            )

        # Categories
        cats = {}
        for idx, (slug, name, desc) in enumerate(DEFAULT_CATEGORIES):
            cat, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'description': desc, 'display_order': idx},
            )
            cats[slug] = cat

        # Realistic Indian Agricultural Products
        product_specs = [
            ('farmer.pb@farm2market.in', 'cereals-grains', 'Pusa Basmati 1121 Rice', '1121 Extra Long', 'quintal', '6800.00', '5', 'A_PLUS', True, '180', 'Punjab'),
            ('farmer.pb@farm2market.in', 'cereals-grains', 'Sharbati Wheat', 'MP/PB Grade', 'quintal', '3100.00', '10', 'A', False, '250', 'Punjab'),
            ('farmer.mh@farm2market.in', 'vegetables', 'Nashik Red Onions', 'Garva Summer', 'quintal', '2250.00', '5', 'A', False, '300', 'Maharashtra'),
            ('farmer.mh@farm2market.in', 'vegetables', 'Roma Vine Tomatoes', 'Hybrid Fresh', 'crate', '620.00', '5', 'A_PLUS', True, '120', 'Maharashtra'),
            ('farmer.ap@farm2market.in', 'spices', 'Guntur Teja Red Chillies', 'S17 Hot', 'quintal', '18500.00', '1', 'A_PLUS', False, '60', 'Andhra Pradesh'),
            ('farmer.ap@farm2market.in', 'spices', 'Erode Turmeric Fingers', 'High Curcumin', 'quintal', '14200.00', '2', 'A', True, '85', 'Andhra Pradesh'),
            ('farmer.gj@farm2market.in', 'fruits', 'Gir Kesar Mangoes', 'GI Certified', 'crate', '1450.00', '3', 'A_PLUS', True, '95', 'Gujarat'),
            ('farmer.gj@farm2market.in', 'oilseeds', 'Saurashtra Groundnuts', 'Bold HPG', 'quintal', '6950.00', '5', 'A', False, '140', 'Gujarat'),
            ('farmer.ka@farm2market.in', 'pulses', 'Organic Tur Dal', 'Unpolished', 'quintal', '11800.00', '2', 'A_PLUS', True, '75', 'Karnataka'),
            ('farmer.ka@farm2market.in', 'dairy-produce', 'Farm Fresh Jaggery Blocks', 'Chemical Free', 'kg', '95.00', '25', 'A', True, '400', 'Karnataka'),
            ('farmer.mh@farm2market.in', 'fruits', 'Nashik Thompson Grapes', 'Seedless Export', 'crate', '1150.00', '4', 'A_PLUS', True, '110', 'Maharashtra'),
            ('farmer.ka@farm2market.in', 'flowers', 'Fresh Marigold Garlands', 'Orange Festive', 'kg', '120.00', '10', 'A', False, '90', 'Karnataka'),
        ]

        products = []
        today = date.today()
        for f_email, cat_slug, name, variety, unit, price, moq, grade, organic, stock, state_name in product_specs:
            slug = slugify(f'{name}-{variety}')
            p, created = Product.objects.get_or_create(
                slug=slug,
                defaults={
                    'farmer': farmers[f_email],
                    'farm': farms[f_email],
                    'category': cats[cat_slug],
                    'name': name,
                    'variety': variety,
                    'description': f'Freshly harvested {name} ({variety}) sourced directly from {farms[f_email].farm_name} in {farms[f_email].district}, {state_name}.',
                    'unit': unit,
                    'price_inr': Decimal(price),
                    'minimum_order_quantity': Decimal(moq),
                    'harvest_date': today - timedelta(days=3),
                    'availability_date': today,
                    'expiry_date': today + timedelta(days=45),
                    'freshness_info': 'Harvested within the last 72 hours',
                    'quality_grade': grade,
                    'certification_info': 'NPOP Organic Certified' if organic else 'Agmark Inspected',
                    'origin_state': farms[f_email].state,
                    'origin_district': farms[f_email].district,
                    'is_organic': organic,
                    'is_negotiable': True,
                    'is_featured': grade == 'A_PLUS',
                    'approval_status': Product.ApprovalStatus.APPROVED,
                    'approved_by': users['admin@farm2market.in'],
                    'approved_at': timezone.now(),
                },
            )
            ProductListing.objects.get_or_create(product=p)
            if created:
                add_stock(product=p, quantity=Decimal(stock), actor=users[f_email], notes='Initial seeded harvest')
                HarvestBatch.objects.get_or_create(
                    batch_code=f'BATCH-{p.id}-{today.year}',
                    defaults={
                        'product': p,
                        'harvest_date': today - timedelta(days=3),
                        'expiry_date': today + timedelta(days=45),
                        'initial_quantity': Decimal(stock),
                        'remaining_quantity': Decimal(stock),
                        'storage_location': f'{farms[f_email].district} Cold Store',
                    },
                )
                insp = QualityInspection.objects.create(
                    product=p,
                    requested_by=users[f_email],
                    inspector=users['inspector@farm2market.in'],
                    status=QualityInspection.Status.PASSED,
                    scheduled_date=today - timedelta(days=1),
                    completed_at=timezone.now(),
                )
                QualityReport.objects.create(
                    inspection=insp,
                    assigned_grade=grade,
                    moisture_percent=Decimal('11.20'),
                    purity_percent=Decimal('98.50'),
                    foreign_matter_percent=Decimal('0.40'),
                    pesticide_residue_clear=True,
                    remarks='Produce inspected and cleared for direct marketplace listing.',
                    is_locked=True,
                )
            products.append(p)

        # Live Competitive Auctions
        now = timezone.now()
        if products and not Auction.objects.exists():
            a1 = Auction.objects.create(
                farmer=farmers['farmer.pb@farm2market.in'],
                product=products[0],
                title='Export-Grade Pusa Basmati 1121 Lot (50 Quintals)',
                quantity=Decimal('50.00'),
                unit='quintal',
                starting_price_inr=Decimal('6400.00'),
                minimum_increment_inr=Decimal('100.00'),
                current_highest_bid_inr=Decimal('6600.00'),
                current_winner=users['wholesaler@farm2market.in'],
                start_time=now - timedelta(hours=2),
                end_time=now + timedelta(days=2),
                status=Auction.Status.LIVE,
            )
            AuctionParticipant.objects.create(auction=a1, buyer=users['wholesaler@farm2market.in'])
            AuctionParticipant.objects.create(auction=a1, buyer=users['retailer@farm2market.in'])
            AuctionBid.objects.create(auction=a1, bidder=users['retailer@farm2market.in'], amount_inr=Decimal('6500.00'), is_winning=False)
            AuctionBid.objects.create(auction=a1, bidder=users['wholesaler@farm2market.in'], amount_inr=Decimal('6600.00'), is_winning=True)

            Auction.objects.create(
                farmer=farmers['farmer.ap@farm2market.in'],
                product=products[4],
                title='Guntur Teja Red Chillies Fresh Harvest (20 Quintals)',
                quantity=Decimal('20.00'),
                unit='quintal',
                starting_price_inr=Decimal('17500.00'),
                minimum_increment_inr=Decimal('250.00'),
                start_time=now - timedelta(hours=1),
                end_time=now + timedelta(days=3),
                status=Auction.Status.LIVE,
            )

        # Sample Bid & Procurement Request
        if products and not Bid.objects.exists():
            bid = Bid.objects.create(
                buyer=users['retailer@farm2market.in'],
                product=products[2],
                requested_quantity=Decimal('20.00'),
                proposed_price_inr=Decimal('2100.00'),
                status=Bid.Status.PENDING,
                buyer_notes='Need weekly supply delivered to Delhi Azadpur hub.',
            )
            BidHistory.objects.create(
                bid=bid,
                actor=users['retailer@farm2market.in'],
                action='BID_SUBMITTED',
                price_per_unit_inr=Decimal('2100.00'),
                quantity=Decimal('20.00'),
                message=bid.buyer_notes,
            )
            ProcurementRequest.objects.create(
                buyer=users['restaurant@farm2market.in'],
                title='Weekly Fresh Vine Tomatoes Supply',
                category=cats['vegetables'],
                required_quantity=Decimal('15.00'),
                unit='crate',
                target_price_inr=Decimal('590.00'),
                delivery_state='MH',
                delivery_district='Pune',
                frequency=ProcurementRequest.Frequency.WEEKLY,
                specifications='Grade A/A+ firm tomatoes for restaurant kitchen.',
            )

        # Sample Completed Order + Payment + Settlement + Shipment + Review
        if products and not Order.objects.exists():
            order = Order.objects.create(
                buyer=users['retailer@farm2market.in'],
                status=Order.Status.COMPLETED,
                source_type='CART',
                subtotal_inr=Decimal('22500.00'),
                platform_fee_inr=Decimal('787.50'),
                delivery_charge_inr=Decimal('0.00'),
                gst_inr=Decimal('39.38'),
                total_inr=Decimal('23326.88'),
                shipping_address={'city': 'New Delhi', 'state': 'DL', 'pincode': '110033'},
                confirmed_at=now - timedelta(days=5),
                delivered_at=now - timedelta(days=2),
                completed_at=now - timedelta(days=1),
            )
            OrderItem.objects.create(
                order=order,
                product=products[2],
                farmer=farmers['farmer.mh@farm2market.in'],
                product_name=products[2].name,
                unit='quintal',
                quantity=Decimal('10.00'),
                fulfilled_quantity=Decimal('10.00'),
                unit_price_inr=Decimal('2250.00'),
                line_total_inr=Decimal('22500.00'),
            )
            Invoice.objects.create(
                order=order,
                subtotal_inr=order.subtotal_inr,
                platform_fee_inr=order.platform_fee_inr,
                delivery_charge_inr=order.delivery_charge_inr,
                gst_inr=order.gst_inr,
                total_inr=order.total_inr,
            )
            pay = Payment.objects.create(
                order=order,
                buyer=users['retailer@farm2market.in'],
                payment_method=Payment.Method.UPI,
                amount_inr=order.total_inr,
                status=Payment.Status.SUCCESS,
                is_mock=True,
                receipt_number='RCPT-DEMO-0001',
                paid_at=now - timedelta(days=5),
            )
            PaymentTransaction.objects.create(
                payment=pay,
                idempotency_key='SEED-DEMO-PAYMENT-0001',
                gateway_txn_id='SBX-TXN-DEMO-0001',
                event_type='CAPTURED',
                amount_inr=order.total_inr,
            )
            Settlement.objects.create(
                order=order,
                farmer=farmers['farmer.mh@farm2market.in'],
                gross_amount_inr=Decimal('22500.00'),
                commission_amount_inr=Decimal('787.50'),
                net_payable_inr=Decimal('21712.50'),
                status=Settlement.Status.SETTLED,
                payout_utr='UTR-DEMO-20261214',
                processed_by=users['finance@farm2market.in'],
                settled_at=now - timedelta(hours=6),
            )
            ship = Shipment.objects.create(
                order=order,
                status=Shipment.Status.DELIVERED,
                vehicle_number='MH-15-TR-4482',
                transporter_name='KisanExpress Freight',
                pickup_address='Niphad, Nashik, MH',
                delivery_address='Azadpur Mandi, New Delhi',
                delivered_at=now - timedelta(days=2),
                recipient_signature_name='Amit Verma',
            )
            DeliveryAssignment.objects.create(
                shipment=ship,
                delivery_partner=users['delivery@farm2market.in'],
                assigned_by=users['logistics@farm2market.in'],
            )
            DeliveryTracking.objects.create(
                shipment=ship,
                status=Shipment.Status.DELIVERED,
                location='Azadpur Mandi, New Delhi',
                remarks='Delivered in good condition',
                updated_by=users['delivery@farm2market.in'],
            )
            Review.objects.create(
                buyer=users['retailer@farm2market.in'],
                order=order,
                farmer=farmers['farmer.mh@farm2market.in'],
                product=products[2],
                farmer_rating=5,
                product_rating=5,
                delivery_rating=5,
                comment='Excellent Nashik onions, uniform grading and timely delivery.',
            )
            SupportTicket.objects.create(
                user=users['buyer@farm2market.in'],
                subject='Question about bulk GST invoicing',
                category='BILLING',
                priority=SupportTicket.Priority.LOW,
                description='How can I download GST-compliant invoices for monthly retail orders?',
            )
            Notification.objects.create(
                user=users['farmer.mh@farm2market.in'],
                title='Welcome to Farm2Market',
                message='Your farm profile is verified and your produce is live.',
                category='VERIFICATION',
            )

        self.stdout.write(self.style.SUCCESS('Farm2Market seed completed successfully! Demo password: Password@123'))
