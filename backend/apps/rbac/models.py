from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel


class RoleCode(models.TextChoices):
    SUPER_ADMIN = 'SUPER_ADMIN', 'Super Admin'
    PLATFORM_ADMIN = 'PLATFORM_ADMIN', 'Platform Admin'
    AGRICULTURAL_OFFICER = 'AGRICULTURAL_OFFICER', 'Agricultural Officer'
    FARMER = 'FARMER', 'Farmer'
    INDIVIDUAL_BUYER = 'INDIVIDUAL_BUYER', 'Individual Buyer'
    RETAILER = 'RETAILER', 'Retailer'
    WHOLESALER = 'WHOLESALER', 'Wholesaler'
    DISTRIBUTOR = 'DISTRIBUTOR', 'Distributor'
    RESTAURANT = 'RESTAURANT', 'Restaurant / Food Business'
    QUALITY_INSPECTOR = 'QUALITY_INSPECTOR', 'Quality Inspector'
    LOGISTICS_MANAGER = 'LOGISTICS_MANAGER', 'Logistics Manager'
    DELIVERY_PARTNER = 'DELIVERY_PARTNER', 'Delivery Partner'
    CUSTOMER_SUPPORT = 'CUSTOMER_SUPPORT', 'Customer Support Agent'
    FINANCE_MANAGER = 'FINANCE_MANAGER', 'Finance Manager'


class Role(TimestampedModel):
    """Represents one of the 14 platform roles or custom administrative roles."""

    code = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_restricted = models.BooleanField(
        default=False,
        help_text='Restricted roles can only be assigned or modified by a Super Admin.',
    )
    is_system_role = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'f2m_roles'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'


class Permission(TimestampedModel):
    """Granular capability permission enforced on backend endpoints."""

    code = models.CharField(max_length=80, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    module = models.CharField(max_length=50, db_index=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_permissions'
        ordering = ['module', 'code']

    def __str__(self):
        return self.code


class RolePermission(TimestampedModel):
    """Maps permissions to roles."""

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='role_permissions')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name='permission_roles')

    class Meta:
        db_table = 'f2m_role_permissions'
        unique_together = ('role', 'permission')


class UserRole(TimestampedModel):
    """Maps users to one or more roles."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='user_roles',
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_assignments')
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_roles',
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = 'f2m_user_roles'
        unique_together = ('user', 'role')


class RoleAssignmentHistory(TimestampedModel):
    """Immutable audit trail of every role assignment and revocation."""

    class Action(models.TextChoices):
        ASSIGNED = 'ASSIGNED', 'Assigned'
        REVOKED = 'REVOKED', 'Revoked'

    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='role_history',
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    action = models.CharField(max_length=20, choices=Action.choices)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='performed_role_changes',
    )
    reason = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_role_assignment_history'
        ordering = ['-created_at']
