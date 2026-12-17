from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from apps.rbac.models import RoleCode
from apps.rbac.services import get_user_permissions

from .models import LoginHistory, UserSession

User = get_user_model()

SELF_REGISTER_ROLES = {
    RoleCode.FARMER,
    RoleCode.INDIVIDUAL_BUYER,
    RoleCode.RETAILER,
    RoleCode.WHOLESALER,
    RoleCode.DISTRIBUTOR,
    RoleCode.RESTAURANT,
    RoleCode.DELIVERY_PARTNER,
}


class UserSummarySerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'public_id', 'email', 'phone', 'full_name',
            'account_status', 'is_email_verified', 'is_phone_verified',
            'state', 'city', 'pincode', 'roles', 'permissions', 'created_at',
        ]
        read_only_fields = ['id', 'public_id', 'account_status', 'is_email_verified', 'created_at']

    def get_roles(self, obj):
        return obj.role_codes

    def get_permissions(self, obj):
        return get_user_permissions(obj)


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    full_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    role_code = serializers.ChoiceField(choices=[(r, r) for r in SELF_REGISTER_ROLES])
    state = serializers.CharField(max_length=10, required=False, allow_blank=True, default='')
    city = serializers.CharField(max_length=100, required=False, allow_blank=True, default='')
    pincode = serializers.CharField(max_length=10, required=False, allow_blank=True, default='')

    def validate_email(self, value):
        email = value.lower().strip()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return email

    def validate_phone(self, value):
        if not value:
            return None
        cleaned = value.strip()
        if User.objects.filter(phone=cleaned).exists():
            raise serializers.ValidationError('A user with this phone number already exists.')
        return cleaned


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs['email'].lower().strip()
        password = attrs['password']
        request = self.context.get('request')
        ip = request.META.get('REMOTE_ADDR') if request else None
        ua = request.META.get('HTTP_USER_AGENT', '')[:512] if request else ''

        user = User.objects.filter(email=email).first()
        if user and user.account_status in (User.AccountStatus.SUSPENDED, User.AccountStatus.DEACTIVATED):
            LoginHistory.objects.create(
                user=user, email_attempted=email, ip_address=ip, user_agent=ua,
                was_successful=False, failure_reason=f'Account {user.account_status}',
            )
            raise serializers.ValidationError('Your account has been suspended or deactivated.')

        auth_user = authenticate(request=request, email=email, password=password)
        if not auth_user:
            LoginHistory.objects.create(
                user=user, email_attempted=email, ip_address=ip, user_agent=ua,
                was_successful=False, failure_reason='Invalid credentials',
            )
            raise serializers.ValidationError('Invalid email or password.')

        LoginHistory.objects.create(
            user=auth_user, email_attempted=email, ip_address=ip, user_agent=ua,
            was_successful=True,
        )
        refresh = RefreshToken.for_user(auth_user)
        UserSession.objects.create(
            user=auth_user,
            jti=str(refresh['jti']),
            ip_address=ip,
            user_agent=ua,
        )
        return {
            'user': auth_user,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = ['id', 'email_attempted', 'ip_address', 'was_successful', 'failure_reason', 'created_at']


class UserSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = ['id', 'ip_address', 'user_agent', 'is_revoked', 'last_activity_at', 'created_at']


class AdminUserManageSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'public_id', 'email', 'phone', 'full_name', 'account_status',
            'is_active', 'is_email_verified', 'state', 'city', 'roles',
            'suspension_reason', 'created_at',
        ]

    def get_roles(self, obj):
        return obj.role_codes
