from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from apps.audit.models import SecurityEvent
from apps.audit.services import log_audit_event, log_security_event

from .models import (
    Permission,
    Role,
    RoleAssignmentHistory,
    RoleCode,
    RolePermission,
    UserRole,
)

ROLE_DEFINITIONS = [
    (RoleCode.SUPER_ADMIN, 'Super Admin', 'Complete system-level administration and restricted role management', True),
    (RoleCode.PLATFORM_ADMIN, 'Platform Admin', 'Marketplace operations, listing moderation, and dispute oversight', True),
    (RoleCode.AGRICULTURAL_OFFICER, 'Agricultural Officer', 'Verify farmer identities, farms, and agricultural documents', False),
    (RoleCode.FARMER, 'Farmer', 'Manage farm profile, list produce, manage inventory, bids, and auctions', False),
    (RoleCode.INDIVIDUAL_BUYER, 'Individual Buyer', 'Browse, bid, purchase produce, pay, and review farmers', False),
    (RoleCode.RETAILER, 'Retailer', 'Manage retail procurement, bulk negotiation, and suppliers', False),
    (RoleCode.WHOLESALER, 'Wholesaler', 'Bulk purchasing, auction participation, and procurement requests', False),
    (RoleCode.DISTRIBUTOR, 'Distributor', 'Coordinate bulk procurement and shipment tracking', False),
    (RoleCode.RESTAURANT, 'Restaurant / Food Business', 'Discover fresh produce and schedule recurring procurement', False),
    (RoleCode.QUALITY_INSPECTOR, 'Quality Inspector', 'Inspect produce, assign quality grades, and submit reports', False),
    (RoleCode.LOGISTICS_MANAGER, 'Logistics Manager', 'Assign delivery partners and monitor fleet shipments', False),
    (RoleCode.DELIVERY_PARTNER, 'Delivery Partner', 'Collect shipments, update transit status, and upload proof of delivery', False),
    (RoleCode.CUSTOMER_SUPPORT, 'Customer Support Agent', 'Manage support tickets and escalate customer disputes', False),
    (RoleCode.FINANCE_MANAGER, 'Finance Manager', 'Review payments, process refunds, and settle farmer payouts', False),
]

PERMISSION_DEFINITIONS = [
    # RBAC & System
    ('rbac.manage', 'Manage roles and permissions', 'rbac'),
    ('rbac.assign_restricted', 'Assign restricted administrative roles', 'rbac'),
    ('system.configure', 'Manage platform system settings', 'system'),
    ('audit.view', 'View audit logs and security events', 'audit'),
    ('users.manage', 'Manage platform users and account status', 'accounts'),
    # Farmers & Farms
    ('farmers.manage_own', 'Manage own farmer and farm profile', 'farmers'),
    ('farmers.verify', 'Verify or reject farmer registrations', 'farmers'),
    ('farmers.view_all', 'View all farmer profiles', 'farmers'),
    # Buyers
    ('buyers.manage_own', 'Manage own buyer and business profile', 'buyers'),
    ('buyers.verify', 'Verify or reject buyer business accounts', 'buyers'),
    ('buyers.view_all', 'View all buyer profiles', 'buyers'),
    # Products & Categories
    ('products.create', 'Create and manage own product listings', 'products'),
    ('products.approve', 'Approve, reject, or moderate product listings', 'products'),
    ('categories.manage', 'Create and manage product categories', 'products'),
    # Inventory
    ('inventory.manage_own', 'Manage own inventory and harvest batches', 'inventory'),
    # Bidding & Auctions
    ('bids.create', 'Submit bids and procurement requests', 'bidding'),
    ('bids.respond', 'Accept, reject, or counter-offer bids', 'bidding'),
    ('auctions.create', 'Create and manage own auctions', 'auctions'),
    ('auctions.bid', 'Participate and place bids in auctions', 'auctions'),
    ('auctions.monitor', 'Monitor and moderate all auctions', 'auctions'),
    # Cart & Orders
    ('orders.create', 'Place orders and manage shopping cart', 'orders'),
    ('orders.fulfil', 'Accept, pack, and fulfil own farm orders', 'orders'),
    ('orders.view_all', 'View and manage all platform orders', 'orders'),
    # Payments & Settlements
    ('payments.initiate', 'Initiate and verify own payments', 'payments'),
    ('payments.manage', 'Review payments, refunds, and financial reports', 'payments'),
    ('settlements.view_own', 'View own farmer settlements', 'settlements'),
    ('settlements.manage', 'Approve and process farmer settlements', 'settlements'),
    ('commissions.manage', 'Configure platform commission rates', 'settlements'),
    # Quality
    ('quality.inspect', 'Perform quality inspections and submit reports', 'quality'),
    ('quality.certify', 'Manage agricultural certifications and records', 'quality'),
    # Logistics
    ('logistics.assign', 'Create shipments and assign delivery partners', 'logistics'),
    ('logistics.deliver', 'Update delivery status and upload proof of delivery', 'logistics'),
    ('logistics.view_all', 'Monitor all shipments and delivery operations', 'logistics'),
    # Reviews, Support, Disputes
    ('reviews.create', 'Submit verified purchase reviews', 'reviews'),
    ('reviews.moderate', 'Moderate published reviews', 'reviews'),
    ('support.manage', 'Manage and escalate support tickets', 'support'),
    ('disputes.create', 'Raise order or payment disputes', 'disputes'),
    ('disputes.resolve', 'Escalate and resolve disputes', 'disputes'),
    # Analytics
    ('analytics.farmer', 'View farmer analytics dashboard', 'analytics'),
    ('analytics.buyer', 'View buyer analytics dashboard', 'analytics'),
    ('analytics.admin', 'View platform-wide analytics and reports', 'analytics'),
]

ROLE_PERMISSION_MAP = {
    RoleCode.SUPER_ADMIN: [p[0] for p in PERMISSION_DEFINITIONS],
    RoleCode.PLATFORM_ADMIN: [
        'users.manage', 'farmers.verify', 'farmers.view_all', 'buyers.verify', 'buyers.view_all',
        'products.approve', 'categories.manage', 'auctions.monitor', 'orders.view_all',
        'reviews.moderate', 'support.manage', 'disputes.resolve', 'analytics.admin', 'audit.view',
        'logistics.view_all', 'commissions.manage',
    ],
    RoleCode.AGRICULTURAL_OFFICER: [
        'farmers.verify', 'farmers.view_all', 'quality.certify',
    ],
    RoleCode.FARMER: [
        'farmers.manage_own', 'products.create', 'inventory.manage_own', 'bids.respond',
        'auctions.create', 'orders.fulfil', 'settlements.view_own', 'analytics.farmer',
        'disputes.create',
    ],
    RoleCode.INDIVIDUAL_BUYER: [
        'buyers.manage_own', 'bids.create', 'auctions.bid', 'orders.create',
        'payments.initiate', 'reviews.create', 'disputes.create', 'analytics.buyer',
    ],
    RoleCode.RETAILER: [
        'buyers.manage_own', 'bids.create', 'auctions.bid', 'orders.create',
        'payments.initiate', 'reviews.create', 'disputes.create', 'analytics.buyer',
    ],
    RoleCode.WHOLESALER: [
        'buyers.manage_own', 'bids.create', 'auctions.bid', 'orders.create',
        'payments.initiate', 'reviews.create', 'disputes.create', 'analytics.buyer',
    ],
    RoleCode.DISTRIBUTOR: [
        'buyers.manage_own', 'bids.create', 'auctions.bid', 'orders.create',
        'payments.initiate', 'reviews.create', 'disputes.create', 'analytics.buyer',
        'logistics.view_all',
    ],
    RoleCode.RESTAURANT: [
        'buyers.manage_own', 'bids.create', 'auctions.bid', 'orders.create',
        'payments.initiate', 'reviews.create', 'disputes.create', 'analytics.buyer',
    ],
    RoleCode.QUALITY_INSPECTOR: [
        'quality.inspect', 'quality.certify', 'farmers.view_all',
    ],
    RoleCode.LOGISTICS_MANAGER: [
        'logistics.assign', 'logistics.view_all', 'orders.view_all',
    ],
    RoleCode.DELIVERY_PARTNER: [
        'logistics.deliver',
    ],
    RoleCode.CUSTOMER_SUPPORT: [
        'support.manage', 'disputes.resolve', 'orders.view_all', 'buyers.view_all', 'farmers.view_all',
    ],
    RoleCode.FINANCE_MANAGER: [
        'payments.manage', 'settlements.manage', 'commissions.manage', 'disputes.resolve',
        'orders.view_all', 'analytics.admin',
    ],
}


def seed_rbac():
    """Idempotently seed all 14 roles, granular permissions, and role-permission mappings."""
    roles = {}
    for code, name, desc, is_restricted in ROLE_DEFINITIONS:
        role, _ = Role.objects.update_or_create(
            code=code,
            defaults={
                'name': name,
                'description': desc,
                'is_restricted': is_restricted,
                'is_system_role': True,
                'is_active': True,
            },
        )
        roles[code] = role

    perms = {}
    for code, name, module in PERMISSION_DEFINITIONS:
        perm, _ = Permission.objects.update_or_create(
            code=code,
            defaults={'name': name, 'module': module},
        )
        perms[code] = perm

    for role_code, perm_codes in ROLE_PERMISSION_MAP.items():
        role = roles[role_code]
        for p_code in perm_codes:
            RolePermission.objects.get_or_create(role=role, permission=perms[p_code])


def user_has_role(user, role_code: str) -> bool:
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    return UserRole.objects.filter(
        user=user, role__code=role_code, is_active=True, role__is_active=True
    ).exists()


def user_has_permission(user, perm_code: str) -> bool:
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    if user.is_superuser or user_has_role(user, RoleCode.SUPER_ADMIN):
        return True
    return RolePermission.objects.filter(
        role__user_assignments__user=user,
        role__user_assignments__is_active=True,
        role__is_active=True,
        permission__code=perm_code,
    ).exists()


def get_user_permissions(user) -> list[str]:
    if not user or not getattr(user, 'is_authenticated', False):
        return []
    if user.is_superuser or user_has_role(user, RoleCode.SUPER_ADMIN):
        return list(Permission.objects.values_list('code', flat=True))
    return list(
        Permission.objects.filter(
            permission_roles__role__user_assignments__user=user,
            permission_roles__role__user_assignments__is_active=True,
            permission_roles__role__is_active=True,
        )
        .distinct()
        .values_list('code', flat=True)
    )


@transaction.atomic
def assign_role(actor, target_user, role_code: str, reason: str = '', request=None):
    """Assign a role to a user with Super Admin protection for restricted roles."""
    try:
        role = Role.objects.get(code=role_code, is_active=True)
    except Role.DoesNotExist:
        raise ValidationError(f'Role {role_code} does not exist.')

    if role.is_restricted:
        is_super = actor and (actor.is_superuser or user_has_role(actor, RoleCode.SUPER_ADMIN))
        if not is_super:
            log_security_event(
                user=actor,
                event_type='ROLE_ESCALATION_ATTEMPT',
                severity=SecurityEvent.Severity.CRITICAL,
                resource=f'role:{role_code}',
                action='ASSIGN',
                request=request,
                description=f'Non-SuperAdmin attempted to assign restricted role {role_code} to {target_user.email}',
            )
            raise PermissionDenied('Only a Super Admin can assign restricted roles.')

    user_role, _ = UserRole.objects.update_or_create(
        user=target_user,
        role=role,
        defaults={'assigned_by': actor, 'is_active': True},
    )
    RoleAssignmentHistory.objects.create(
        target_user=target_user,
        role=role,
        action=RoleAssignmentHistory.Action.ASSIGNED,
        performed_by=actor,
        reason=reason,
    )
    log_audit_event(
        actor=actor,
        action='ROLE_ASSIGNED',
        resource_type='UserRole',
        resource_id=str(user_role.id),
        request=request,
        details={'target_user': target_user.email, 'role': role_code, 'reason': reason},
    )
    return user_role


@transaction.atomic
def revoke_role(actor, target_user, role_code: str, reason: str = '', request=None):
    role = Role.objects.filter(code=role_code).first()
    if not role:
        raise ValidationError(f'Role {role_code} does not exist.')
    if role.is_restricted:
        is_super = actor and (actor.is_superuser or user_has_role(actor, RoleCode.SUPER_ADMIN))
        if not is_super:
            raise PermissionDenied('Only a Super Admin can revoke restricted roles.')

    UserRole.objects.filter(user=target_user, role=role).update(is_active=False)
    RoleAssignmentHistory.objects.create(
        target_user=target_user,
        role=role,
        action=RoleAssignmentHistory.Action.REVOKED,
        performed_by=actor,
        reason=reason,
    )
    log_audit_event(
        actor=actor,
        action='ROLE_REVOKED',
        resource_type='UserRole',
        resource_id=str(target_user.id),
        request=request,
        details={'target_user': target_user.email, 'role': role_code, 'reason': reason},
    )
