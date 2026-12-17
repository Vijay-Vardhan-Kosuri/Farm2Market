from rest_framework import viewsets

from apps.rbac.permissions import HasRBACPermission

from .models import AuditLog, SecurityEvent
from .serializers import AuditLogSerializer, SecurityEventSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related('actor').all()
    serializer_class = AuditLogSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {'GET': ['audit.view']}
    filterset_fields = ['action', 'resource_type', 'actor']
    search_fields = ['actor_email', 'resource_type', 'request_path']


class SecurityEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SecurityEvent.objects.select_related('user').all()
    serializer_class = SecurityEventSerializer
    permission_classes = [HasRBACPermission]
    required_permissions = {'GET': ['audit.view']}
    filterset_fields = ['event_type', 'severity']
    search_fields = ['resource', 'description', 'user__email']
