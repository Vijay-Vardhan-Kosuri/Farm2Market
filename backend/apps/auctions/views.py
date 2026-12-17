from decimal import Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.farmers.models import FarmerProfile, VerificationStatus
from apps.rbac.permissions import HasRBACPermission

from .models import Auction, AuctionBid, AuctionParticipant
from .serializers import AuctionBidSerializer, AuctionSerializer
from .services import close_auction, place_auction_bid


class AuctionViewSet(viewsets.ModelViewSet):
    queryset = Auction.objects.select_related('farmer', 'product', 'current_winner').all()
    serializer_class = AuctionSerializer
    filterset_fields = ['status', 'product', 'farmer']
    search_fields = ['title', 'product__name', 'farmer__farm_display_name']

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'bids'):
            return [AllowAny()]
        return [HasRBACPermission()]

    required_permissions = {
        'create': ['auctions.create'],
        'update': ['auctions.create'],
        'partial_update': ['auctions.create'],
        'participate': ['auctions.bid'],
        'place_bid': ['auctions.bid'],
        'close': ['auctions.create', 'auctions.monitor'],
    }

    def perform_create(self, serializer):
        farmer = FarmerProfile.objects.filter(user=self.request.user).first()
        if not farmer or farmer.verification_status != VerificationStatus.APPROVED:
            raise ValidationError('Only verified farmers can create auctions.')
        serializer.save(farmer=farmer, status=Auction.Status.LIVE)

    @action(detail=True, methods=['post'])
    def participate(self, request, pk=None):
        auction = self.get_object()
        AuctionParticipant.objects.get_or_create(auction=auction, buyer=request.user)
        return Response({'detail': 'Registered as auction participant.'})

    @action(detail=True, methods=['get', 'post'], url_path='bids')
    def bids(self, request, pk=None):
        auction = self.get_object()
        if request.method == 'GET':
            qs = AuctionBid.objects.select_related('bidder').filter(auction=auction)
            return Response(AuctionBidSerializer(qs, many=True).data)
        amount = Decimal(str(request.data.get('amount_inr', '0')))
        updated_auction, bid = place_auction_bid(auction_id=auction.id, bidder=request.user, amount_inr=amount)
        return Response(
            {
                'auction': AuctionSerializer(updated_auction).data,
                'bid': AuctionBidSerializer(bid).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        auction = self.get_object()
        if (
            auction.farmer.user != request.user
            and not request.user.has_role('PLATFORM_ADMIN')
            and not request.user.has_role('SUPER_ADMIN')
        ):
            raise PermissionDenied('Not authorized to close this auction.')
        closed_auction, order = close_auction(auction_id=auction.id)
        return Response({
            'auction': AuctionSerializer(closed_auction).data,
            'order_id': order.id if order else None,
            'order_number': order.order_number if order else None,
        })
