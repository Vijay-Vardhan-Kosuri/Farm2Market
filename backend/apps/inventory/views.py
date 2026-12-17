from decimal import Decimal

from django.core.exceptions import PermissionDenied
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.rbac.permissions import HasRBACPermission

from .models import HarvestBatch, Inventory, InventoryMovement
from .serializers import (
    HarvestBatchSerializer,
    InventoryMovementSerializer,
    InventorySerializer,
)
from .services import add_stock


class InventoryViewSet(viewsets.ModelViewSet):
    serializer_class = InventorySerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['inventory.manage_own', 'orders.view_all'],
        'PATCH': ['inventory.manage_own'],
        'PUT': ['inventory.manage_own'],
        'adjust': ['inventory.manage_own'],
        'movements': ['inventory.manage_own', 'orders.view_all'],
    }

    def get_queryset(self):
        user = self.request.user
        if user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return Inventory.objects.select_related('product', 'product__farmer__user').all()
        return Inventory.objects.select_related('product').filter(product__farmer__user=user)

    @action(detail=True, methods=['post'])
    def adjust(self, request, pk=None):
        inv = self.get_object()
        if inv.product.farmer.user != request.user and not request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('You cannot modify another farmer inventory.')
        qty = Decimal(str(request.data.get('quantity', '0')))
        notes = request.data.get('notes', 'Farmer stock addition')
        updated = add_stock(product=inv.product, quantity=qty, actor=request.user, notes=notes)
        return Response(InventorySerializer(updated).data)

    @action(detail=True, methods=['get'])
    def movements(self, request, pk=None):
        inv = self.get_object()
        qs = InventoryMovement.objects.filter(inventory=inv)
        return Response(InventoryMovementSerializer(qs, many=True).data)


class HarvestBatchViewSet(viewsets.ModelViewSet):
    serializer_class = HarvestBatchSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['inventory.manage_own', 'quality.inspect'],
        'POST': ['inventory.manage_own'],
        'PATCH': ['inventory.manage_own'],
        'DELETE': ['inventory.manage_own'],
    }

    def get_queryset(self):
        user = self.request.user
        if user.has_role('QUALITY_INSPECTOR') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return HarvestBatch.objects.select_related('product').all()
        return HarvestBatch.objects.filter(product__farmer__user=user)

    def perform_create(self, serializer):
        product = serializer.validated_data['product']
        if product.farmer.user != self.request.user and not self.request.user.has_role('SUPER_ADMIN'):
            raise PermissionDenied('You can only add harvest batches to your own products.')
        batch = serializer.save()
        add_stock(
            product=product,
            quantity=batch.initial_quantity,
            actor=self.request.user,
            notes=f'Harvest batch {batch.batch_code}',
            ref_type='HarvestBatch',
            ref_id=str(batch.id),
        )
