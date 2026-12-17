from rest_framework import viewsets

from apps.farmers.models import FarmerProfile
from apps.rbac.permissions import HasRBACPermission, IsOwnerOrAdmin

from .models import CropHistory, FarmDetail
from .serializers import CropHistorySerializer, FarmDetailSerializer


class FarmDetailViewSet(viewsets.ModelViewSet):
    serializer_class = FarmDetailSerializer
    permission_classes = [HasRBACPermission, IsOwnerOrAdmin]
    owner_field = 'farmer.user'
    required_permissions = {
        'GET': ['farmers.manage_own', 'farmers.view_all'],
        'POST': ['farmers.manage_own'],
        'PATCH': ['farmers.manage_own'],
        'PUT': ['farmers.manage_own'],
        'DELETE': ['farmers.manage_own'],
    }

    def get_queryset(self):
        user = self.request.user
        if user.has_role('AGRICULTURAL_OFFICER') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return FarmDetail.objects.select_related('farmer', 'farmer__user').all()
        return FarmDetail.objects.filter(farmer__user=user)

    def perform_create(self, serializer):
        profile, _ = FarmerProfile.objects.get_or_create(
            user=self.request.user,
            defaults={'farm_display_name': f"{self.request.user.full_name}'s Farm"},
        )
        serializer.save(farmer=profile)


class CropHistoryViewSet(viewsets.ModelViewSet):
    serializer_class = CropHistorySerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['farmers.manage_own', 'farmers.view_all'],
        'POST': ['farmers.manage_own'],
        'PATCH': ['farmers.manage_own'],
        'DELETE': ['farmers.manage_own'],
    }

    def get_queryset(self):
        user = self.request.user
        if user.has_role('AGRICULTURAL_OFFICER') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return CropHistory.objects.select_related('farm').all()
        return CropHistory.objects.filter(farm__farmer__user=user)
