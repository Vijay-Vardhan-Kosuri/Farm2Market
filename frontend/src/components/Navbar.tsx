import { Link, useNavigate } from 'react-router-dom';
import {
  Bell,
  Gavel,
  LayoutDashboard,
  LogOut,
  Menu,
  ShoppingCart,
  Sprout,
  User,
  X,
} from 'lucide-react';
import { useState } from 'react';
import { useAuthStore } from '../store/authStore';

export function Navbar() {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const getDashboardPath = () => {
    if (!user) return '/login';
    const roles = user.roles;
    if (roles.includes('SUPER_ADMIN') || roles.includes('PLATFORM_ADMIN')) return '/admin';
    if (roles.includes('AGRICULTURAL_OFFICER')) return '/admin/farmer-verification';
    if (roles.includes('QUALITY_INSPECTOR')) return '/admin/quality';
    if (roles.includes('LOGISTICS_MANAGER') || roles.includes('DELIVERY_PARTNER')) return '/admin/logistics';
    if (roles.includes('FINANCE_MANAGER')) return '/admin/settlements';
    if (roles.includes('CUSTOMER_SUPPORT')) return '/admin/disputes';
    if (roles.includes('FARMER')) return '/farmer';
    return '/buyer';
  };

  const getNotificationsPath = () => {
    if (!user) return '/login';
    if (user.roles.includes('FARMER')) return '/farmer/notifications';
    if (
      user.roles.includes('SUPER_ADMIN') ||
      user.roles.includes('PLATFORM_ADMIN') ||
      user.roles.includes('AGRICULTURAL_OFFICER') ||
      user.roles.includes('QUALITY_INSPECTOR') ||
      user.roles.includes('LOGISTICS_MANAGER') ||
      user.roles.includes('DELIVERY_PARTNER') ||
      user.roles.includes('FINANCE_MANAGER') ||
      user.roles.includes('CUSTOMER_SUPPORT')
    ) {
      return '/admin/audit';
    }
    return '/buyer/notifications';
  };

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <header className="sticky top-0 z-40 border-b border-forest-700 bg-forest-600 text-beige-50">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-8">
          <Link to="/" className="flex items-center gap-2 text-lg font-bold tracking-tight">
            <Sprout className="h-6 w-6 text-harvest-400" />
            <span>Farm2Market</span>
          </Link>
          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-beige-100">
            <Link to="/products" className="hover:text-white transition-colors">Marketplace</Link>
            <Link to="/categories" className="hover:text-white transition-colors">Categories</Link>
            <Link to="/auctions" className="inline-flex items-center gap-1 hover:text-white transition-colors">
              <Gavel className="h-3.5 w-3.5" /> Auctions
            </Link>
            <Link to="/farmers" className="hover:text-white transition-colors">Farmers</Link>
            <Link to="/how-it-works" className="hover:text-white transition-colors">How It Works</Link>
          </nav>
        </div>

        <div className="hidden md:flex items-center gap-3">
          {user ? (
            <>
              <Link to="/buyer/cart" className="rounded-md p-2 text-beige-100 hover:bg-forest-700" title="Shopping Cart">
                <ShoppingCart className="h-5 w-5" />
              </Link>
              <Link to={getNotificationsPath()} className="rounded-md p-2 text-beige-100 hover:bg-forest-700" title="Notifications">
                <Bell className="h-5 w-5" />
              </Link>
              <Link
                to={getDashboardPath()}
                className="inline-flex items-center gap-1.5 rounded-md bg-forest-700 px-3 py-1.5 text-sm font-medium hover:bg-forest-800"
              >
                <LayoutDashboard className="h-4 w-4" />
                Dashboard
              </Link>
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1 rounded-md px-2.5 py-1.5 text-sm text-beige-200 hover:bg-forest-700"
                title="Logout"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-sm font-medium hover:bg-forest-700">
                <User className="h-4 w-4" /> Sign In
              </Link>
              <Link to="/register" className="btn-accent">
                Register Free
              </Link>
            </>
          )}
        </div>

        <button
          className="md:hidden rounded-md p-2 hover:bg-forest-700"
          onClick={() => setMobileOpen(!mobileOpen)}
          aria-label="Toggle navigation"
        >
          {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {mobileOpen && (
        <div className="md:hidden border-t border-forest-700 bg-forest-700 px-4 py-3 space-y-2 text-sm">
          <Link to="/products" className="block py-1.5" onClick={() => setMobileOpen(false)}>Marketplace</Link>
          <Link to="/categories" className="block py-1.5" onClick={() => setMobileOpen(false)}>Categories</Link>
          <Link to="/auctions" className="block py-1.5" onClick={() => setMobileOpen(false)}>Auctions</Link>
          <Link to="/farmers" className="block py-1.5" onClick={() => setMobileOpen(false)}>Farmers</Link>
          {user ? (
            <>
              <Link to={getDashboardPath()} className="block py-1.5 font-medium" onClick={() => setMobileOpen(false)}>Dashboard</Link>
              <button onClick={handleLogout} className="block py-1.5 text-beige-200">Logout</button>
            </>
          ) : (
            <div className="flex gap-2 pt-2">
              <Link to="/login" className="btn-secondary flex-1" onClick={() => setMobileOpen(false)}>Sign In</Link>
              <Link to="/register" className="btn-accent flex-1" onClick={() => setMobileOpen(false)}>Register</Link>
            </div>
          )}
        </div>
      )}
    </header>
  );
}
