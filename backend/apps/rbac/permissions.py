from rest_framework.permissions import BasePermission

from apps.rbac.models import RoleCode
from apps.rbac.services import user_has_permission, user_has_role


class HasRBACPermission(BasePermission):
    """
    Enforces backend RBAC permissions on DRF views.
    Views define `required_permissions` as either:
      - list[str]: required for all methods
      - dict[str, list[str]]: mapping HTTP method (or action name) to permission codes
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if not user.is_active or user.account_status in ('SUSPENDED', 'DEACTIVATED'):
            return False

        # Super Admin has unrestricted platform access
        if user.is_superuser or user_has_role(user, RoleCode.SUPER_ADMIN):
            return True

        required = getattr(view, 'required_permissions', None)
        if not required:
            return True

        if isinstance(required, dict):
            action = getattr(view, 'action', None)
            if action and action in required:
                perms = required[action]
            else:
                perms = required.get(request.method, [])
        else:
            perms = required

        if not perms:
            return True

        return any(user_has_permission(user, p) for p in perms)


class IsSuperAdmin(BasePermission):
    """Strictly allows only Super Admin users."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        return user.is_superuser or user_has_role(user, RoleCode.SUPER_ADMIN)


class IsOwnerOrAdmin(BasePermission):
    """Object-level permission validating ownership or administrative privilege."""

    owner_field = 'user'

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser or user_has_role(user, RoleCode.SUPER_ADMIN) or user_has_role(user, RoleCode.PLATFORM_ADMIN):
            return True
        owner_field = getattr(view, 'owner_field', self.owner_field)
        owner = obj
        for part in owner_field.split('.'):
            owner = getattr(owner, part, None)
            if owner is None:
                return False
        return owner == user
