import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, Sprout } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import { getApiErrorMessage } from '../services/api';

const DEMO_ACCOUNTS = [
  { label: 'Super Admin', email: 'superadmin@farm2market.in' },
  { label: 'Platform Admin', email: 'admin@farm2market.in' },
  { label: 'Farmer (MH)', email: 'farmer.mh@farm2market.in' },
  { label: 'Retailer Buyer', email: 'retailer@farm2market.in' },
  { label: 'Agri Officer', email: 'officer@farm2market.in' },
  { label: 'Quality Inspector', email: 'inspector@farm2market.in' },
  { label: 'Logistics Manager', email: 'logistics@farm2market.in' },
  { label: 'Finance Manager', email: 'finance@farm2market.in' },
];

export function LoginPage() {
  const login = useAuthStore((s) => s.login);
  const isLoading = useAuthStore((s) => s.isLoading);
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');

  const routeByRoles = (roles: string[]) => {
    if (roles.includes('SUPER_ADMIN') || roles.includes('PLATFORM_ADMIN')) navigate('/admin');
    else if (roles.includes('AGRICULTURAL_OFFICER')) navigate('/admin/farmer-verification');
    else if (roles.includes('QUALITY_INSPECTOR')) navigate('/admin/quality');
    else if (roles.includes('LOGISTICS_MANAGER') || roles.includes('DELIVERY_PARTNER')) navigate('/admin/logistics');
    else if (roles.includes('FINANCE_MANAGER')) navigate('/admin/settlements');
    else if (roles.includes('CUSTOMER_SUPPORT')) navigate('/admin/disputes');
    else if (roles.includes('FARMER')) navigate('/farmer');
    else navigate('/buyer');
  };

  const performLogin = async (targetEmail: string, targetPassword: string) => {
    setError('');
    setInfo('');
    const normalizedEmail = targetEmail.trim().toLowerCase();
    if (!normalizedEmail || !targetPassword) {
      setError('Please enter both your email address and password.');
      return;
    }
    try {
      const user = await login(normalizedEmail, targetPassword);
      routeByRoles(user.roles);
    } catch (err: any) {
      setError(getApiErrorMessage(err, 'Invalid email or password.'));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await performLogin(email, password);
  };

  const handleDemoClick = (demoEmail: string, label: string) => {
    setError('');
    setEmail(demoEmail);
    setPassword('Password@123');
    setInfo(`${label} credentials filled. Click "Sign In" to continue.`);
  };

  return (
    <div className="mx-auto max-w-md px-4 py-12">
      <div className="card p-8">
        <div className="flex flex-col items-center text-center mb-6">
          <div className="rounded-full bg-forest-50 p-3 text-forest-600 border border-forest-100">
            <Sprout className="h-7 w-7" />
          </div>
          <h1 className="mt-3 text-2xl font-bold text-soil-900">Sign in to Farm2Market</h1>
          <p className="mt-1 text-sm text-soil-700">Access your agricultural trading workspace</p>
        </div>

        {error && (
          <div className="mb-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800" role="alert">
            {error}
          </div>
        )}

        {info && !error && (
          <div className="mb-4 rounded-md border border-forest-200 bg-forest-50 px-3 py-2 text-xs text-forest-800">
            {info}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-soil-900 mb-1">Email Address</label>
            <input
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="input-field"
              placeholder="name@farm2market.in"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-soil-900 mb-1">Password</label>
            <div className="relative">
              <input
                type={showPassword ? 'text' : 'password'}
                required
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input-field pr-10"
                placeholder="Enter password"
              />
              <button
                type="button"
                onClick={() => setShowPassword((prev) => !prev)}
                className="absolute right-2.5 top-2 text-olive-600 hover:text-soil-900"
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
          </div>
          <button type="submit" disabled={isLoading} className="btn-primary w-full py-2.5">
            {isLoading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-6 border-t border-beige-200 pt-4">
          <p className="text-xs font-semibold uppercase tracking-wider text-olive-600 mb-2">
            Seeded Demo Accounts (Password: Password@123)
          </p>
          <div className="grid grid-cols-2 gap-1.5">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                onClick={() => handleDemoClick(acc.email, acc.label)}
                className={`rounded border px-2 py-1.5 text-left text-xs transition-colors ${
                  email === acc.email
                    ? 'border-forest-600 bg-forest-50'
                    : 'border-beige-300 bg-white hover:border-forest-500'
                }`}
              >
                <div className="font-medium text-soil-900">{acc.label}</div>
                <div className="text-[10px] text-soil-700 truncate">{acc.email}</div>
              </button>
            ))}
          </div>
        </div>

        <p className="mt-6 text-center text-sm text-soil-700">
          New to Farm2Market?{' '}
          <Link to="/register" className="font-medium text-forest-600 hover:underline">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}
