import uuid

from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models
from django.utils import timezone

from apps.core.models import TimestampedModel
from apps.core.validators import validate_indian_phone


class UserManager(BaseUserManager):
    """Custom manager for email-based User authentication."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_email_verified', True)
        extra_fields.setdefault('account_status', User.AccountStatus.ACTIVE)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, TimestampedModel):
    """Primary user entity for Farm2Market supporting all 14 RBAC roles."""

    class AccountStatus(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        PENDING_VERIFICATION = 'PENDING_VERIFICATION', 'Pending Verification'
        SUSPENDED = 'SUSPENDED', 'Suspended'
        DEACTIVATED = 'DEACTIVATED', 'Deactivated'

    public_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, db_index=True)
    email = models.EmailField(unique=True, max_length=255, db_index=True)
    phone = models.CharField(
        max_length=15,
        unique=True,
        null=True,
        blank=True,
        validators=[validate_indian_phone],
    )
    full_name = models.CharField(max_length=150)
    account_status = models.CharField(
        max_length=25,
        choices=AccountStatus.choices,
        default=AccountStatus.ACTIVE,
        db_index=True,
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)
    state = models.CharField(max_length=10, blank=True)
    city = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    suspension_reason = models.TextField(blank=True)
    suspended_at = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        db_table = 'f2m_users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email', 'account_status']),
        ]

    def __str__(self):
        return f'{self.full_name} ({self.email})'

    @property
    def role_codes(self):
        return list(
            self.user_roles.filter(is_active=True)
            .select_related('role')
            .values_list('role__code', flat=True)
        )

    def has_role(self, role_code: str) -> bool:
        return self.user_roles.filter(role__code=role_code, is_active=True).exists()

    def suspend(self, reason: str = ''):
        self.account_status = self.AccountStatus.SUSPENDED
        self.is_active = False
        self.suspension_reason = reason
        self.suspended_at = timezone.now()
        self.save(update_fields=['account_status', 'is_active', 'suspension_reason', 'suspended_at', 'updated_at'])

    def activate(self):
        self.account_status = self.AccountStatus.ACTIVE
        self.is_active = True
        self.suspension_reason = ''
        self.suspended_at = None
        self.save(update_fields=['account_status', 'is_active', 'suspension_reason', 'suspended_at', 'updated_at'])


class EmailVerificationToken(TimestampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_tokens')
    token = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        db_table = 'f2m_email_verification_tokens'

    def is_valid(self) -> bool:
        return not self.is_used and self.expires_at > timezone.now()


class PasswordResetToken(TimestampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_tokens')
    token = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        db_table = 'f2m_password_reset_tokens'

    def is_valid(self) -> bool:
        return not self.is_used and self.expires_at > timezone.now()


class LoginHistory(TimestampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_history', null=True, blank=True)
    email_attempted = models.EmailField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    was_successful = models.BooleanField(default=False, db_index=True)
    failure_reason = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'f2m_login_history'
        ordering = ['-created_at']


class UserSession(TimestampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    jti = models.CharField(max_length=255, unique=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    is_revoked = models.BooleanField(default=False)
    last_activity_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'f2m_user_sessions'
        ordering = ['-last_activity_at']
