from rest_framework import serializers

from .models import AuditLog, SecurityEvent


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            'id', 'actor', 'actor_email', 'action', 'resource_type', 'resource_id',
            'http_method', 'request_path', 'status_code', 'ip_address', 'details', 'created_at',
        ]


class SecurityEventSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True, default='')

    class Meta:
        model = SecurityEvent
        fields = [
            'id', 'user', 'user_email', 'event_type', 'severity', 'resource',
            'action', 'ip_address', 'description', 'request_context', 'created_at',
        ]
