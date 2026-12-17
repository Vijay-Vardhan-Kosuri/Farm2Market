from django.utils import timezone
from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.notifications.services import create_notification
from apps.rbac.permissions import HasRBACPermission

from .models import FarmerDocument, FarmerProfile, VerificationStatus
from .serializers import (
    FarmerDocumentSerializer,
    FarmerProfileSerializer,
    FarmerVerificationDecisionSerializer,
    PublicFarmerDirectorySerializer,
)


class PublicFarmerDirectoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Public directory of verified farmers."""
    queryset = FarmerProfile.objects.select_related('user').filter(
        verification_status=VerificationStatus.APPROVED
    )
    serializer_class = PublicFarmerDirectorySerializer
    permission_classes = [AllowAny]
    filterset_fields = ['user__state']
    search_fields = ['farm_display_name', 'user__full_name', 'user__city', 'bio']
    ordering_fields = ['rating_avg', 'reputation_score', 'experience_years', 'created_at']


class FarmerOwnProfileView(generics.RetrieveUpdateAPIView):
    """Farmer manages their own farmer profile (creates if missing on PUT/PATCH)."""
    serializer_class = FarmerProfileSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['farmers.manage_own'],
        'PUT': ['farmers.manage_own'],
        'PATCH': ['farmers.manage_own'],
    }

    def get_object(self):
        profile, _ = FarmerProfile.objects.get_or_create(
            user=self.request.user,
            defaults={'farm_display_name': f"{self.request.user.full_name}'s Farm"},
        )
        return profile


class FarmerDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = FarmerDocumentSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['farmers.manage_own', 'farmers.verify'],
        'POST': ['farmers.manage_own'],
        'DELETE': ['farmers.manage_own'],
    }

    def get_queryset(self):
        user = self.request.user
        if user.has_role('AGRICULTURAL_OFFICER') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return FarmerDocument.objects.select_related('farmer', 'farmer__user').all()
        return FarmerDocument.objects.filter(farmer__user=user)

    def perform_create(self, serializer):
        profile, _ = FarmerProfile.objects.get_or_create(
            user=self.request.user,
            defaults={'farm_display_name': f"{self.request.user.full_name}'s Farm"},
        )
        serializer.save(farmer=profile)


class FarmerVerificationViewSet(viewsets.ReadOnlyModelViewSet):
    """Agricultural Officer & Admin verification queue for farmers."""
    queryset = FarmerProfile.objects.select_related('user').prefetch_related('documents').all()
    serializer_class = FarmerProfileSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['farmers.verify', 'farmers.view_all'],
        'decide': ['farmers.verify'],
    }
    filterset_fields = ['verification_status', 'user__state']
    search_fields = ['farm_display_name', 'user__full_name', 'user__email']

    @action(detail=True, methods=['post'])
    def decide(self, request, pk=None):
        farmer = self.get_object()
        serializer = FarmerVerificationDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        decision = serializer.validated_data['decision']
        reason = serializer.validated_data.get('reason', '')

        farmer.verification_status = decision
        if decision == VerificationStatus.APPROVED:
            farmer.verified_by = request.user
            farmer.verified_at = timezone.now()
            farmer.rejection_reason = ''
            farmer.documents.update(verification_status=VerificationStatus.APPROVED)
        elif decision == VerificationStatus.REJECTED:
            farmer.rejection_reason = reason
            farmer.documents.update(verification_status=VerificationStatus.REJECTED, reviewer_notes=reason)
        farmer.save()

        log_audit_event(
            actor=request.user,
            action=f'FARMER_VERIFICATION_{decision}',
            resource_type='FarmerProfile',
            resource_id=str(farmer.id),
            request=request,
            details={'reason': reason},
        )
        create_notification(
            user=farmer.user,
            title=f'Farmer Verification {decision.title()}',
            message=f'Your farmer registration status is now {decision}. {reason}'.strip(),
            category='VERIFICATION',
            reference_id=str(farmer.id),
        )
        return Response(FarmerProfileSerializer(farmer).data)
