import { Link, Outlet, useLocation } from 'react-router-dom';
import { LucideIcon } from 'lucide-react';
import { Navbar } from '../components/Navbar';
import { useAuthStore } from '../store/authStore';

export interface NavItem {
  label: string;
  to: string;
  icon: LucideIcon;
}

interface Props {
  title: string;
  subtitle?: string;
  navItems: NavItem[];
}

export function DashboardLayout({ title, subtitle, navItems }: Props) {
  const location = useLocation();
  const user = useAuthStore((s) => s.user);

  return (
    <div className="min-h-screen flex flex-col bg-beige-100">
      <Navbar />
      <div className="mx-auto flex w-full max-w-7xl flex-1 gap-6 px-4 py-6 sm:px-6 lg:px-8">
        <aside className="hidden lg:block w-60 shrink-0">
          <div className="card p-4 sticky top-20">
            <div className="border-b border-beige-200 pb-3 mb-3">
              <p className="text-xs font-semibold uppercase tracking-wider text-olive-600">{title}</p>
              <p className="mt-0.5 text-sm font-semibold text-soil-900 truncate">{user?.full_name}</p>
              <p className="text-xs text-soil-700 truncate">{user?.roles.join(', ')}</p>
            </div>
            <nav className="space-y-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                const active = location.pathname === item.to;
                return (
                  <Link
                    key={item.to}
                    to={item.to}
                    className={`flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                      active
                        ? 'bg-forest-600 text-beige-50'
                        : 'text-soil-900 hover:bg-beige-200'
                    }`}
                  >
                    <Icon className="h-4 w-4 shrink-0" />
                    <span className="truncate">{item.label}</span>
                  </Link>
                );
              })}
            </nav>
          </div>
        </aside>

        <main className="flex-1 min-w-0">
          {subtitle && (
            <div className="mb-4">
              <h1 className="text-xl font-bold text-soil-900">{title}</h1>
              <p className="text-sm text-soil-700">{subtitle}</p>
            </div>
          )}
          <Outlet />
        </main>
      </div>
    </div>
  );
}
