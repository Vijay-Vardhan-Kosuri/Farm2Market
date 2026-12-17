from .models import AuditLog, SecurityEvent


def get_client_ip(request):
    if not request:
        return None
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def log_audit_event(
    *,
    actor=None,
    action: str,
    resource_type: str,
    resource_id: str = '',
    request=None,
    status_code: int = None,
    details: dict = None,
):
    return AuditLog.objects.create(
        actor=actor if (actor and getattr(actor, 'is_authenticated', False)) else None,
        actor_email=getattr(actor, 'email', '') if actor else '',
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id or ''),
        http_method=request.method if request else '',
        request_path=request.path[:500] if request else '',
        status_code=status_code,
        ip_address=get_client_ip(request),
        user_agent=(request.META.get('HTTP_USER_AGENT', '')[:512] if request else ''),
        details=details or {},
    )


def log_security_event(
    *,
    user=None,
    event_type: str,
    severity: str = SecurityEvent.Severity.MEDIUM,
    resource: str = '',
    action: str = '',
    request=None,
    description: str = '',
    request_context: dict = None,
):
    return SecurityEvent.objects.create(
        user=user if (user and getattr(user, 'is_authenticated', False)) else None,
        event_type=event_type,
        severity=severity,
        resource=resource[:255],
        action=action[:80],
        ip_address=get_client_ip(request),
        user_agent=(request.META.get('HTTP_USER_AGENT', '')[:512] if request else ''),
        description=description,
        request_context=request_context or {},
    )
