from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db.models import Avg, Count
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.orders.models import Order
from apps.rbac.permissions import HasRBACPermission

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    buyer_name = serializers.CharField(source='buyer.full_name', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'buyer', 'buyer_name', 'order', 'farmer', 'product',
            'product_name', 'farmer_rating', 'product_rating', 'delivery_rating',
            'comment', 'is_verified_purchase', 'moderation_status', 'created_at',
        ]
        read_only_fields = ['buyer', 'is_verified_purchase', 'moderation_status']


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    filterset_fields = ['farmer', 'product', 'moderation_status']

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [HasRBACPermission()]

    required_permissions = {
        'create': ['reviews.create'],
        'moderate': ['reviews.moderate'],
    }

    def get_queryset(self):
        qs = Review.objects.select_related('buyer', 'product', 'farmer')
        if self.request.user.is_authenticated and (
            self.request.user.has_role('PLATFORM_ADMIN') or self.request.user.has_role('SUPER_ADMIN')
        ):
            return qs
        return qs.filter(moderation_status=Review.ModerationStatus.PUBLISHED)

    def perform_create(self, serializer):
        order = serializer.validated_data['order']
        if order.buyer != self.request.user:
            raise ValidationError('You can only review your own completed orders.')
        if order.status not in (Order.Status.DELIVERED, Order.Status.COMPLETED):
            raise ValidationError('Reviews can only be submitted after delivery.')
        review = serializer.save(buyer=self.request.user, is_verified_purchase=True)
        # Update farmer reputation metrics
        farmer = review.farmer
        agg = Review.objects.filter(
            farmer=farmer, moderation_status=Review.ModerationStatus.PUBLISHED
        ).aggregate(avg=Avg('farmer_rating'), cnt=Count('id'))
        farmer.rating_avg = Decimal(str(round(agg['avg'] or 0, 2)))
        farmer.total_reviews = agg['cnt'] or 0
        farmer.reputation_score = Decimal(str(round(float(farmer.rating_avg) * 20, 2)))
        farmer.save(update_fields=['rating_avg', 'total_reviews', 'reputation_score', 'updated_at'])

    @action(detail=True, methods=['post'])
    def moderate(self, request, pk=None):
        review = self.get_object()
        new_status = request.data.get('status', Review.ModerationStatus.HIDDEN)
        review.moderation_status = new_status
        review.save(update_fields=['moderation_status', 'updated_at'])
        return Response(ReviewSerializer(review).data)
