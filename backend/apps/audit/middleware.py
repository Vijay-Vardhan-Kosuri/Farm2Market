from apps.audit.models import SecurityEvent
from apps.audit.services import log_audit_event, log_security_event


class SecurityAuditMiddleware:
    """Automatically records 401/403 security events and sensitive API mutations."""

    MUTATING_METHODS = {'POST', 'PUT', 'PATCH', 'DELETE'}

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.path.startswith('/api/'):
            user = getattr(request, 'user', None)
            if response.status_code in (401, 403):
                log_security_event(
                    user=user,
                    event_type='PERMISSION_DENIED' if response.status_code == 403 else 'UNAUTHORIZED_ACCESS',
                    severity=SecurityEvent.Severity.HIGH if response.status_code == 403 else SecurityEvent.Severity.MEDIUM,
                    resource=request.path,
                    action=request.method,
                    request=request,
                    description=f'HTTP {response.status_code} on {request.method} {request.path}',
                    request_context={
                        'query_params': dict(request.GET),
                        'status_code': response.status_code,
                    },
                )
            elif request.method in self.MUTATING_METHODS and response.status_code < 400:
                if user and getattr(user, 'is_authenticated', False):
                    log_audit_event(
                        actor=user,
                        action=f'API_{request.method}',
                        resource_type=self._infer_resource(request.path),
                        request=request,
                        status_code=response.status_code,
                    )

        return response

    @staticmethod
    def _infer_resource(path: str) -> str:
        parts = [p for p in path.split('/') if p]
        # /api/v1/<resource>/...
        if len(parts) >= 3 and parts[0] == 'api':
            return parts[2]
        return path
