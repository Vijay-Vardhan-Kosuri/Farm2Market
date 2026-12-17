# Security Guidelines

- **JWT Auth**: Access tokens expire after 30 minutes; refresh tokens rotate and are blacklisted after logout/rotation.
- **Backend RBAC**: Every sensitive view enforces `HasRBACPermission` / `IsSuperAdmin` plus object-level ownership checks.
- **Audit Logging**: `SecurityAuditMiddleware` automatically logs every HTTP `401` and `403` to `f2m_security_events` and state-changing API requests to `f2m_audit_logs`.
- **Restricted Role Escalation**: Only `SUPER_ADMIN` can assign `SUPER_ADMIN` or `PLATFORM_ADMIN`. Attempts by other users trigger a `CRITICAL` security event (`ROLE_ESCALATION_ATTEMPT`).
- **Payment Safety**: Never stores card numbers, CVVs, or UPI PINs. Webhook/verification endpoints are idempotent.
- **Secrets**: Never commit `.env` files. Copy `.env.example` and configure secrets via environment variables or GitHub Secrets.
- **Input & File Validation**: Indian mobile, IFSC, PAN, GSTIN regex validators plus strict image/document extension and 10 MB size checks.
