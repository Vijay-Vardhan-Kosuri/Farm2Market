from decimal import Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.notifications.services import create_notification
from apps.orders.services import create_order_from_agreement
from apps.rbac.permissions import HasRBACPermission

from .models import Bid, BidHistory, ProcurementRequest
from .serializers import BidSerializer, ProcurementRequestSerializer


class BidViewSet(viewsets.ModelViewSet):
    serializer_class = BidSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['bids.create', 'bids.respond', 'orders.view_all'],
        'POST': ['bids.create'],
        'counter': ['bids.respond'],
        'accept': ['bids.respond'],
        'reject': ['bids.respond', 'bids.create'],
        'confirm_counter': ['bids.create'],
    }
    filterset_fields = ['status', 'product']

    def get_queryset(self):
        user = self.request.user
        qs = Bid.objects.select_related('buyer', 'product', 'product__farmer', 'product__farmer__user').prefetch_related('history')
        if user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return qs
        if user.has_role('FARMER'):
            return qs.filter(Q(product__farmer__user=user) | Q(buyer=user)).distinct()
        return qs.filter(buyer=user)

    @transaction.atomic
    def perform_create(self, serializer):
        product = serializer.validated_data['product']
        if product.farmer.user == self.request.user:
            raise ValidationError('Farmers cannot bid on their own products.')
        bid = serializer.save(buyer=self.request.user)
        BidHistory.objects.create(
            bid=bid,
            actor=self.request.user,
            action='BID_SUBMITTED',
            price_per_unit_inr=bid.proposed_price_inr,
            quantity=bid.requested_quantity,
            message=bid.buyer_notes,
        )
        create_notification(
            user=product.farmer.user,
            title='New Price Bid Received',
            message=f'{self.request.user.full_name} offered ₹{bid.proposed_price_inr}/{product.unit} for {bid.requested_quantity} {product.unit} of {product.name}.',
            category='BID',
            reference_id=str(bid.id),
        )

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def counter(self, request, pk=None):
        bid = self.get_object()
        if bid.product.farmer.user != request.user and not request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('Only the product farmer can send a counter-offer.')
        if bid.status not in (Bid.Status.PENDING, Bid.Status.COUNTERED):
            raise ValidationError('Cannot counter a bid that is already finalized.')
        counter_price = Decimal(str(request.data.get('counter_price_inr', '0')))
        if counter_price <= 0:
            raise ValidationError('Counter price must be greater than zero.')
        notes = request.data.get('notes', '')
        bid.counter_price_inr = counter_price
        bid.farmer_notes = notes
        bid.status = Bid.Status.COUNTERED
        bid.save()
        BidHistory.objects.create(
            bid=bid,
            actor=request.user,
            action='COUNTER_OFFER',
            price_per_unit_inr=counter_price,
            quantity=bid.requested_quantity,
            message=notes,
        )
        create_notification(
            user=bid.buyer,
            title='Counter-Offer Received',
            message=f'Farmer countered with ₹{counter_price}/{bid.product.unit} for {bid.product.name}.',
            category='BID',
            reference_id=str(bid.id),
        )
        return Response(BidSerializer(bid).data)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def accept(self, request, pk=None):
        bid = Bid.objects.select_for_update().get(pk=pk)
        if bid.product.farmer.user != request.user and not request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('Only the product farmer can accept this bid.')
        if bid.status not in (Bid.Status.PENDING, Bid.Status.COUNTERED):
            raise ValidationError('Bid is no longer open for acceptance.')
        agreed_price = bid.counter_price_inr or bid.proposed_price_inr
        bid.agreed_price_inr = agreed_price
        bid.status = Bid.Status.CONVERTED
        bid.save()
        BidHistory.objects.create(
            bid=bid,
            actor=request.user,
            action='BID_ACCEPTED',
            price_per_unit_inr=agreed_price,
            quantity=bid.requested_quantity,
            message='Bid accepted by farmer and converted to order.',
        )
        order = create_order_from_agreement(
            buyer=bid.buyer,
            product=bid.product,
            quantity=bid.requested_quantity,
            unit_price_inr=agreed_price,
            source_type='BID',
            source_id=str(bid.id),
        )
        create_notification(
            user=bid.buyer,
            title='Bid Accepted & Order Created',
            message=f'Your bid for {bid.product.name} was accepted at ₹{agreed_price}. Order #{order.order_number} created.',
            category='ORDER',
            reference_id=str(order.id),
        )
        return Response({'bid': BidSerializer(bid).data, 'order_id': order.id, 'order_number': order.order_number})

    @action(detail=True, methods=['post'], url_path='confirm-counter')
    @transaction.atomic
    def confirm_counter(self, request, pk=None):
        bid = Bid.objects.select_for_update().get(pk=pk)
        if bid.buyer != request.user:
            raise PermissionDenied('Only the buyer can confirm this counter-offer.')
        if bid.status != Bid.Status.COUNTERED or not bid.counter_price_inr:
            raise ValidationError('No active counter-offer to confirm.')
        bid.agreed_price_inr = bid.counter_price_inr
        bid.status = Bid.Status.CONVERTED
        bid.save()
        BidHistory.objects.create(
            bid=bid,
            actor=request.user,
            action='COUNTER_CONFIRMED',
            price_per_unit_inr=bid.agreed_price_inr,
            quantity=bid.requested_quantity,
            message='Buyer confirmed counter-offer.',
        )
        order = create_order_from_agreement(
            buyer=bid.buyer,
            product=bid.product,
            quantity=bid.requested_quantity,
            unit_price_inr=bid.agreed_price_inr,
            source_type='BID',
            source_id=str(bid.id),
        )
        create_notification(
            user=bid.product.farmer.user,
            title='Counter-Offer Confirmed',
            message=f'{bid.buyer.full_name} confirmed your counter-offer for {bid.product.name}. Order #{order.order_number} created.',
            category='ORDER',
            reference_id=str(order.id),
        )
        return Response({'bid': BidSerializer(bid).data, 'order_id': order.id, 'order_number': order.order_number})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def reject(self, request, pk=None):
        bid = self.get_object()
        if bid.product.farmer.user != request.user and bid.buyer != request.user and not request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('Not authorized to reject this bid.')
        reason = request.data.get('reason', 'Declined')
        bid.status = Bid.Status.REJECTED
        bid.farmer_notes = reason
        bid.save()
        BidHistory.objects.create(
            bid=bid,
            actor=request.user,
            action='BID_REJECTED',
            price_per_unit_inr=bid.proposed_price_inr,
            quantity=bid.requested_quantity,
            message=reason,
        )
        return Response(BidSerializer(bid).data)


class ProcurementRequestViewSet(viewsets.ModelViewSet):
    serializer_class = ProcurementRequestSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['bids.create', 'bids.respond', 'orders.view_all'],
        'POST': ['bids.create'],
        'PATCH': ['bids.create'],
    }
    filterset_fields = ['status', 'category', 'frequency', 'delivery_state']

    def get_queryset(self):
        user = self.request.user
        if user.has_role('FARMER') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return ProcurementRequest.objects.select_related('buyer', 'category').all()
        return ProcurementRequest.objects.select_related('buyer', 'category').filter(buyer=user)

    def perform_create(self, serializer):
        serializer.save(buyer=self.request.user)
