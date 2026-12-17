from django.utils import timezone
from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.farmers.models import VerificationStatus
from apps.farmers.serializers import FarmerVerificationDecisionSerializer
from apps.notifications.services import create_notification
from apps.rbac.permissions import HasRBACPermission

from .models import BusinessAddress, BusinessProfile, BuyerProfile
from .serializers import (
    BusinessAddressSerializer,
    BusinessProfileSerializer,
    BuyerProfileSerializer,
)


def _infer_buyer_category(user):
    roles = user.role_codes
    for cat in ('RETAILER', 'WHOLESALER', 'DISTRIBUTOR', 'RESTAURANT'):
        if cat in roles:
            return cat
    return BuyerProfile.BuyerCategory.INDIVIDUAL


class BuyerOwnProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = BuyerProfileSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['buyers.manage_own'],
        'PUT': ['buyers.manage_own'],
        'PATCH': ['buyers.manage_own'],
    }

    def get_object(self):
        cat = _infer_buyer_category(self.request.user)
        default_status = (
            VerificationStatus.APPROVED
            if cat == BuyerProfile.BuyerCategory.INDIVIDUAL
            else VerificationStatus.PENDING
        )
        profile, _ = BuyerProfile.objects.get_or_create(
            user=self.request.user,
            defaults={'buyer_category': cat, 'verification_status': default_status},
        )
        return profile


class BusinessProfileUpsertView(generics.RetrieveUpdateAPIView):
    serializer_class = BusinessProfileSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['buyers.manage_own'],
        'PUT': ['buyers.manage_own'],
        'PATCH': ['buyers.manage_own'],
    }

    def get_object(self):
        cat = _infer_buyer_category(self.request.user)
        buyer, _ = BuyerProfile.objects.get_or_create(
            user=self.request.user,
            defaults={'buyer_category': cat, 'verification_status': VerificationStatus.PENDING},
        )
        biz, _ = BusinessProfile.objects.get_or_create(
            buyer=buyer,
            defaults={'business_name': f"{self.request.user.full_name} Enterprises"},
        )
        return biz


class BusinessAddressViewSet(viewsets.ModelViewSet):
    serializer_class = BusinessAddressSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['buyers.manage_own'],
        'POST': ['buyers.manage_own'],
        'PATCH': ['buyers.manage_own'],
        'DELETE': ['buyers.manage_own'],
    }

    def get_queryset(self):
        return BusinessAddress.objects.filter(buyer__user=self.request.user)

    def perform_create(self, serializer):
        buyer, _ = BuyerProfile.objects.get_or_create(
            user=self.request.user,
            defaults={'buyer_category': _infer_buyer_category(self.request.user)},
        )
        if serializer.validated_data.get('is_default'):
            BusinessAddress.objects.filter(buyer=buyer).update(is_default=False)
        serializer.save(buyer=buyer)


class BuyerVerificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BuyerProfile.objects.select_related('user', 'business_profile').all()
    serializer_class = BuyerProfileSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['buyers.verify', 'buyers.view_all'],
        'decide': ['buyers.verify'],
    }
    filterset_fields = ['buyer_category', 'verification_status']
    search_fields = ['user__full_name', 'user__email', 'business_profile__business_name']

    @action(detail=True, methods=['post'])
    def decide(self, request, pk=None):
        buyer = self.get_object()
        serializer = FarmerVerificationDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        decision = serializer.validated_data['decision']
        reason = serializer.validated_data.get('reason', '')

        buyer.verification_status = decision
        if decision == VerificationStatus.APPROVED:
            buyer.verified_by = request.user
            buyer.verified_at = timezone.now()
            buyer.rejection_reason = ''
        elif decision == VerificationStatus.REJECTED:
            buyer.rejection_reason = reason
        buyer.save()

        log_audit_event(
            actor=request.user,
            action=f'BUYER_VERIFICATION_{decision}',
            resource_type='BuyerProfile',
            resource_id=str(buyer.id),
            request=request,
            details={'reason': reason},
        )
        create_notification(
            user=buyer.user,
            title=f'Business Verification {decision.title()}',
            message=f'Your buyer account verification status is now {decision}. {reason}'.strip(),
            category='VERIFICATION',
            reference_id=str(buyer.id),
        )
        return Response(BuyerProfileSerializer(buyer).data)
