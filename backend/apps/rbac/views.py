from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Permission, Role, RoleAssignmentHistory, RolePermission, UserRole
from .permissions import HasRBACPermission, IsSuperAdmin
from .serializers import (
    AssignRoleInputSerializer,
    PermissionSerializer,
    RoleAssignmentHistorySerializer,
    RoleSerializer,
    UserRoleSerializer,
)
from .services import assign_role, revoke_role

User = get_user_model()


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsSuperAdmin]

    @action(detail=True, methods=['post'], url_path='permissions')
    def set_permissions(self, request, pk=None):
        role = self.get_object()
        perm_codes = request.data.get('permissions', [])
        perms = Permission.objects.filter(code__in=perm_codes)
        RolePermission.objects.filter(role=role).delete()
        RolePermission.objects.bulk_create([RolePermission(role=role, permission=p) for p in perms])
        return Response(RoleSerializer(role).data)


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {'GET': ['rbac.manage']}


class UserRoleViewSet(viewsets.ViewSet):
    permission_classes = [HasRBACPermission]
    required_permissions = {
        'list': ['rbac.manage', 'users.manage'],
        'assign': ['rbac.manage'],
        'revoke': ['rbac.manage'],
        'history': ['rbac.manage', 'audit.view'],
    }

    def list(self, request):
        qs = UserRole.objects.select_related('user', 'role').filter(is_active=True)
        user_id = request.query_params.get('user_id')
        if user_id:
            qs = qs.filter(user_id=user_id)
        return Response(UserRoleSerializer(qs, many=True).data)

    @action(detail=False, methods=['post'])
    def assign(self, request):
        serializer = AssignRoleInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target_user = get_object_or_404(User, pk=serializer.validated_data['user_id'])
        user_role = assign_role(
            actor=request.user,
            target_user=target_user,
            role_code=serializer.validated_data['role_code'],
            reason=serializer.validated_data.get('reason', ''),
            request=request,
        )
        return Response(UserRoleSerializer(user_role).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def revoke(self, request):
        serializer = AssignRoleInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target_user = get_object_or_404(User, pk=serializer.validated_data['user_id'])
        revoke_role(
            actor=request.user,
            target_user=target_user,
            role_code=serializer.validated_data['role_code'],
            reason=serializer.validated_data.get('reason', ''),
            request=request,
        )
        return Response({'detail': 'Role revoked successfully.'})

    @action(detail=False, methods=['get'])
    def history(self, request):
        qs = RoleAssignmentHistory.objects.select_related('target_user', 'role', 'performed_by').all()[:100]
        return Response(RoleAssignmentHistorySerializer(qs, many=True).data)
