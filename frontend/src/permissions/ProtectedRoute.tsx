import { Navigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

interface Props {
  children: React.ReactNode;
  allowedRoles?: string[];
  requiredPermission?: string;
}

export function ProtectedRoute({ children, allowedRoles, requiredPermission }: Props) {
  const user = useAuthStore((s) => s.user);
  const hasPermission = useAuthStore((s) => s.hasPermission);

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (user.roles.includes('SUPER_ADMIN')) {
    return <>{children}</>;
  }

  if (allowedRoles && allowedRoles.length > 0) {
    const ok = allowedRoles.some((r) => user.roles.includes(r));
    if (!ok) {
      return (
        <div className="mx-auto max-w-xl py-20 text-center">
          <div className="card p-8">
            <h1 className="text-xl font-semibold text-soil-900">Access Denied</h1>
            <p className="mt-2 text-sm text-soil-700">
              Your account role does not have permission to view this section.
            </p>
          </div>
        </div>
      );
    }
  }

  if (requiredPermission && !hasPermission(requiredPermission)) {
    return (
      <div className="mx-auto max-w-xl py-20 text-center">
        <div className="card p-8">
          <h1 className="text-xl font-semibold text-soil-900">Permission Required</h1>
          <p className="mt-2 text-sm text-soil-700">
            Missing required permission: <code className="text-xs">{requiredPermission}</code>
          </p>
        </div>
      </div>
    );
  }

  return <>{children}</>;
}
