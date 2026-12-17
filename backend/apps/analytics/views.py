from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.auctions.models import Auction
from apps.bidding.models import Bid
from apps.buyers.models import BuyerProfile
from apps.disputes.models import Dispute
from apps.farmers.models import FarmerProfile, VerificationStatus
from apps.inventory.models import Inventory
from apps.orders.models import Order, OrderItem
from apps.payments.models import Payment
from apps.products.models import Product, SavedProduct
from apps.rbac.permissions import HasRBACPermission
from apps.settlements.models import Settlement

User = get_user_model()


class FarmerAnalyticsView(APIView):
    permission_classes = [HasRBACPermission]
    required_permissions = ['analytics.farmer']

    def get(self, request):
        farmer = FarmerProfile.objects.filter(user=request.user).first()
        if not farmer:
            return Response({
                'total_sales_inr': '0.00',
                'active_listings': 0,
                'pending_orders': 0,
                'completed_orders': 0,
                'accepted_bids': 0,
                'pending_settlement_inr': '0.00',
                'completed_settlement_inr': '0.00',
                'low_stock_products': 0,
                'recent_revenue_series': [],
            })

        items = OrderItem.objects.filter(farmer=farmer)
        total_sales = items.exclude(order__status=Order.Status.CANCELLED).aggregate(s=Sum('line_total_inr'))['s'] or Decimal('0.00')
        pending_orders = Order.objects.filter(
            items__farmer=farmer, status__in=[Order.Status.CONFIRMED, Order.Status.PACKING, Order.Status.READY_FOR_PICKUP]
        ).distinct().count()
        completed_orders = Order.objects.filter(
            items__farmer=farmer, status=Order.Status.COMPLETED
        ).distinct().count()
        active_listings = Product.objects.filter(farmer=farmer, approval_status=Product.ApprovalStatus.APPROVED).count()
        accepted_bids = Bid.objects.filter(product__farmer=farmer, status__in=[Bid.Status.ACCEPTED, Bid.Status.CONVERTED]).count()
        pending_settle = Settlement.objects.filter(
            farmer=farmer, status__in=[Settlement.Status.PENDING, Settlement.Status.APPROVED]
        ).aggregate(s=Sum('net_payable_inr'))['s'] or Decimal('0.00')
        paid_settle = Settlement.objects.filter(
            farmer=farmer, status=Settlement.Status.SETTLED
        ).aggregate(s=Sum('net_payable_inr'))['s'] or Decimal('0.00')
        low_stock = sum(1 for inv in Inventory.objects.filter(product__farmer=farmer) if inv.is_low_stock)

        by_product = list(
            items.values('product_name').annotate(revenue=Sum('line_total_inr')).order_by('-revenue')[:6]
        )

        return Response({
            'total_sales_inr': str(total_sales),
            'active_listings': active_listings,
            'pending_orders': pending_orders,
            'completed_orders': completed_orders,
            'accepted_bids': accepted_bids,
            'pending_settlement_inr': str(pending_settle),
            'completed_settlement_inr': str(paid_settle),
            'low_stock_products': low_stock,
            'revenue_by_product': [
                {'name': r['product_name'], 'revenue': float(r['revenue'] or 0)} for r in by_product
            ],
        })


class BuyerAnalyticsView(APIView):
    permission_classes = [HasRBACPermission]
    required_permissions = ['analytics.buyer']

    def get(self, request):
        orders = Order.objects.filter(buyer=request.user)
        total_spend = orders.exclude(status=Order.Status.CANCELLED).aggregate(s=Sum('total_inr'))['s'] or Decimal('0.00')
        active_bids = Bid.objects.filter(buyer=request.user, status__in=[Bid.Status.PENDING, Bid.Status.COUNTERED]).count()
        saved_count = SavedProduct.objects.filter(user=request.user).count()
        by_status = list(orders.values('status').annotate(count=Count('id')))

        return Response({
            'total_orders': orders.count(),
            'total_spending_inr': str(total_spend),
            'active_bids': active_bids,
            'saved_products': saved_count,
            'orders_by_status': by_status,
        })


class AdminAnalyticsView(APIView):
    permission_classes = [HasRBACPermission]
    required_permissions = ['analytics.admin']

    def get(self, request):
        gmv = Order.objects.exclude(status=Order.Status.CANCELLED).aggregate(s=Sum('total_inr'))['s'] or Decimal('0.00')
        platform_rev = Order.objects.exclude(status=Order.Status.CANCELLED).aggregate(s=Sum('platform_fee_inr'))['s'] or Decimal('0.00')
        payments_ok = Payment.objects.filter(status=Payment.Status.SUCCESS).aggregate(s=Sum('amount_inr'))['s'] or Decimal('0.00')

        return Response({
            'total_users': User.objects.count(),
            'verified_farmers': FarmerProfile.objects.filter(verification_status=VerificationStatus.APPROVED).count(),
            'pending_farmer_verifications': FarmerProfile.objects.filter(verification_status=VerificationStatus.PENDING).count(),
            'active_buyers': BuyerProfile.objects.count(),
            'active_listings': Product.objects.filter(approval_status=Product.ApprovalStatus.APPROVED).count(),
            'live_auctions': Auction.objects.filter(status=Auction.Status.LIVE).count(),
            'total_orders': Order.objects.count(),
            'open_disputes': Dispute.objects.filter(status__in=[Dispute.Status.OPEN, Dispute.Status.ESCALATED]).count(),
            'gmv_inr': str(gmv),
            'platform_revenue_inr': str(platform_rev),
            'successful_payments_inr': str(payments_ok),
        })
