from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasRBACPermission
from apps.rbac.services import assign_role, seed_rbac

from .models import (
    EmailVerificationToken,
    LoginHistory,
    PasswordResetToken,
    UserSession,
)
from .serializers import (
    AdminUserManageSerializer,
    LoginHistorySerializer,
    LoginSerializer,
    RegisterSerializer,
    UserSessionSerializer,
    UserSummarySerializer,
)

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [AllowAny]

    @transaction.atomic
    def post(self, request):
        seed_rbac()
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = User.objects.create_user(
            email=data['email'],
            password=data['password'],
            full_name=data['full_name'],
            phone=data.get('phone'),
            state=data.get('state', ''),
            city=data.get('city', ''),
            pincode=data.get('pincode', ''),
        )
        assign_role(actor=None, target_user=user, role_code=data['role_code'], reason='Self registration', request=request)

        token_obj = EmailVerificationToken.objects.create(
            user=user,
            expires_at=timezone.now() + timedelta(hours=24),
        )
        refresh = RefreshToken.for_user(user)
        log_audit_event(
            actor=user,
            action='USER_REGISTERED',
            resource_type='User',
            resource_id=str(user.id),
            request=request,
            details={'role': data['role_code']},
        )
        return Response(
            {
                'user': UserSummarySerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'verification_token': str(token_obj.token),
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        return Response({
            'user': UserSummarySerializer(payload['user']).data,
            'access': payload['access'],
            'refresh': payload['refresh'],
        })


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get('refresh')
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                UserSession.objects.filter(user=request.user, jti=str(token['jti'])).update(is_revoked=True)
                token.blacklist()
            except Exception:
                pass
        return Response({'detail': 'Logged out successfully.'})


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        token_val = request.data.get('token')
        token_obj = get_object_or_404(EmailVerificationToken, token=token_val)
        if not token_obj.is_valid():
            return Response({'detail': 'Verification token expired or already used.'}, status=status.HTTP_400_BAD_REQUEST)
        token_obj.is_used = True
        token_obj.save(update_fields=['is_used', 'updated_at'])
        token_obj.user.is_email_verified = True
        token_obj.user.save(update_fields=['is_email_verified', 'updated_at'])
        return Response({'detail': 'Email verified successfully.'})


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get('email') or '').lower().strip()
        user = User.objects.filter(email=email).first()
        token_str = None
        if user:
            token_obj = PasswordResetToken.objects.create(
                user=user,
                expires_at=timezone.now() + timedelta(hours=2),
            )
            token_str = str(token_obj.token)
        return Response({
            'detail': 'If an account exists for this email, a password reset token has been generated.',
            'reset_token': token_str,
        })


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        token_val = request.data.get('token')
        new_password = request.data.get('new_password', '')
        if len(new_password) < 8:
            return Response({'detail': 'Password must be at least 8 characters.'}, status=status.HTTP_400_BAD_REQUEST)
        token_obj = get_object_or_404(PasswordResetToken, token=token_val)
        if not token_obj.is_valid():
            return Response({'detail': 'Reset token expired or already used.'}, status=status.HTTP_400_BAD_REQUEST)
        token_obj.is_used = True
        token_obj.save(update_fields=['is_used', 'updated_at'])
        token_obj.user.set_password(new_password)
        token_obj.user.save(update_fields=['password', 'updated_at'])
        return Response({'detail': 'Password updated successfully.'})


class MeView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSummarySerializer

    def get_object(self):
        return self.request.user


class MyLoginHistoryView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = LoginHistorySerializer

    def get_queryset(self):
        return LoginHistory.objects.filter(user=self.request.user)


class MySessionsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSessionSerializer

    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user, is_revoked=False)


class AdminUserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = AdminUserManageSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'GET': ['users.manage'],
        'POST': ['users.manage'],
        'PATCH': ['users.manage'],
        'PUT': ['users.manage'],
        'DELETE': ['users.manage'],
        'suspend': ['users.manage'],
        'activate': ['users.manage'],
    }
    filterset_fields = ['account_status', 'is_email_verified', 'state']
    search_fields = ['email', 'full_name', 'phone']

    @action(detail=True, methods=['post'])
    def suspend(self, request, pk=None):
        user = self.get_object()
        reason = request.data.get('reason', 'Suspended by administrator')
        user.suspend(reason=reason)
        log_audit_event(
            actor=request.user,
            action='USER_SUSPENDED',
            resource_type='User',
            resource_id=str(user.id),
            request=request,
            details={'reason': reason},
        )
        return Response(AdminUserManageSerializer(user).data)

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.activate()
        log_audit_event(
            actor=request.user,
            action='USER_ACTIVATED',
            resource_type='User',
            resource_id=str(user.id),
            request=request,
        )
        return Response(AdminUserManageSerializer(user).data)
