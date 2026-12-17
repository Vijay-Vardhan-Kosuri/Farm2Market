from django.core.exceptions import PermissionDenied, ValidationError
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.farmers.models import FarmerProfile, VerificationStatus
from apps.notifications.services import create_notification
from apps.rbac.permissions import HasRBACPermission

from .filters import ProductFilter
from .models import Category, Product, RecentlyViewedProduct, SavedProduct
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    RecentlyViewedProductSerializer,
    SavedProductSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    lookup_field = 'slug'

    def get_permissions(self):
        if self.request.method in ('GET', 'HEAD', 'OPTIONS'):
            return [AllowAny()]
        return [HasRBACPermission()]

    required_permissions = {
        'POST': ['categories.manage'],
        'PUT': ['categories.manage'],
        'PATCH': ['categories.manage'],
        'DELETE': ['categories.manage'],
    }


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    filterset_class = ProductFilter
    search_fields = ['name', 'variety', 'description', 'origin_district', 'farmer__farm_display_name']
    ordering_fields = ['price_inr', 'created_at', 'harvest_date', 'farmer__rating_avg']

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'search'):
            return [AllowAny()]
        return [HasRBACPermission()]

    required_permissions = {
        'create': ['products.create'],
        'update': ['products.create'],
        'partial_update': ['products.create'],
        'destroy': ['products.create', 'products.approve'],
        'approve': ['products.approve'],
        'reject': ['products.approve'],
        'my_products': ['products.create'],
    }

    def get_queryset(self):
        qs = Product.objects.select_related('farmer', 'farmer__user', 'category', 'inventory').prefetch_related(
            'images', 'variants'
        )
        user = self.request.user
        if self.action in ('approve', 'reject') or (
            user.is_authenticated and (user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN') or user.has_role('QUALITY_INSPECTOR'))
        ):
            return qs
        if self.action == 'my_products' and user.is_authenticated:
            return qs.filter(farmer__user=user)
        if user.is_authenticated and self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return qs.filter(farmer__user=user)
        return qs.filter(approval_status=Product.ApprovalStatus.APPROVED)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if request.user.is_authenticated:
            RecentlyViewedProduct.objects.update_or_create(
                user=request.user, product=instance
            )
        return Response(self.get_serializer(instance).data)

    def perform_create(self, serializer):
        farmer = FarmerProfile.objects.filter(user=self.request.user).first()
        if not farmer or farmer.verification_status != VerificationStatus.APPROVED:
            raise ValidationError('Only verified farmers can list products.')
        serializer.save(farmer=farmer)

    def perform_update(self, serializer):
        if serializer.instance.farmer.user != self.request.user and not self.request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('You can only modify your own products.')
        serializer.save()

    @action(detail=False, methods=['get'])
    def search(self, request):
        return self.list(request)

    @action(detail=False, methods=['get'], url_path='my-products')
    def my_products(self, request):
        return self.list(request)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        product = self.get_object()
        product.approval_status = Product.ApprovalStatus.APPROVED
        product.approved_by = request.user
        product.approved_at = timezone.now()
        product.rejection_reason = ''
        product.save()
        log_audit_event(
            actor=request.user,
            action='PRODUCT_APPROVED',
            resource_type='Product',
            resource_id=str(product.id),
            request=request,
        )
        create_notification(
            user=product.farmer.user,
            title='Product Listing Approved',
            message=f'Your product "{product.name}" has been approved and is live on Farm2Market.',
            category='PRODUCT',
            reference_id=str(product.id),
        )
        return Response(ProductSerializer(product).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        product = self.get_object()
        reason = request.data.get('reason', 'Does not meet marketplace listing standards.')
        product.approval_status = Product.ApprovalStatus.REJECTED
        product.rejection_reason = reason
        product.save()
        log_audit_event(
            actor=request.user,
            action='PRODUCT_REJECTED',
            resource_type='Product',
            resource_id=str(product.id),
            request=request,
            details={'reason': reason},
        )
        create_notification(
            user=product.farmer.user,
            title='Product Listing Rejected',
            message=f'Your product "{product.name}" was rejected: {reason}',
            category='PRODUCT',
            reference_id=str(product.id),
        )
        return Response(ProductSerializer(product).data)


class SavedProductViewSet(viewsets.ModelViewSet):
    serializer_class = SavedProductSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedProduct.objects.select_related('product', 'product__category', 'product__farmer').filter(
            user=self.request.user
        )

    def create(self, request, *args, **kwargs):
        product_id = request.data.get('product')
        obj, created = SavedProduct.objects.get_or_create(user=request.user, product_id=product_id)
        return Response(SavedProductSerializer(obj).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class RecentlyViewedViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RecentlyViewedProductSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return RecentlyViewedProduct.objects.select_related('product').filter(user=self.request.user)[:20]
