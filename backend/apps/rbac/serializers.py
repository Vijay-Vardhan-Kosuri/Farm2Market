from rest_framework import serializers

from .models import Permission, Role, RoleAssignmentHistory, UserRole


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'code', 'name', 'module', 'description']


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ['id', 'code', 'name', 'description', 'is_restricted', 'is_system_role', 'is_active', 'permissions']

    def get_permissions(self, obj):
        return list(
            obj.role_permissions.select_related('permission').values_list('permission__code', flat=True)
        )


class UserRoleSerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source='role.code', read_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = UserRole
        fields = ['id', 'user', 'user_email', 'role', 'role_code', 'role_name', 'is_active', 'created_at']


class RoleAssignmentHistorySerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source='role.code', read_only=True)
    target_email = serializers.EmailField(source='target_user.email', read_only=True)
    actor_email = serializers.EmailField(source='performed_by.email', read_only=True, default='')

    class Meta:
        model = RoleAssignmentHistory
        fields = ['id', 'target_user', 'target_email', 'role_code', 'action', 'actor_email', 'reason', 'created_at']


class AssignRoleInputSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    role_code = serializers.CharField(max_length=40)
    reason = serializers.CharField(required=False, allow_blank=True, default='')
