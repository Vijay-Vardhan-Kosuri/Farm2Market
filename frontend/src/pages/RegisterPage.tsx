import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Sprout } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import { getApiErrorMessage } from '../services/api';

const ROLE_OPTIONS = [
  { code: 'FARMER', label: 'Farmer / Producer' },
  { code: 'INDIVIDUAL_BUYER', label: 'Individual Buyer' },
  { code: 'RETAILER', label: 'Retailer' },
  { code: 'WHOLESALER', label: 'Wholesaler' },
  { code: 'DISTRIBUTOR', label: 'Distributor' },
  { code: 'RESTAURANT', label: 'Restaurant / Food Business' },
  { code: 'DELIVERY_PARTNER', label: 'Delivery Partner' },
];

export function RegisterPage() {
  const register = useAuthStore((s) => s.register);
  const isLoading = useAuthStore((s) => s.isLoading);
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    password: '',
    role_code: 'FARMER',
    state: 'MH',
    city: '',
  });
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const user = await register(form);
      if (user.roles.includes('FARMER')) navigate('/farmer');
      else navigate('/buyer');
    } catch (err: any) {
      setError(getApiErrorMessage(err, 'Registration failed. Please check your details.'));
    }
  };

  return (
    <div className="mx-auto max-w-lg px-4 py-10">
      <div className="card p-8">
        <div className="flex flex-col items-center text-center mb-6">
          <Sprout className="h-8 w-8 text-forest-600" />
          <h1 className="mt-2 text-2xl font-bold text-soil-900">Create Farm2Market Account</h1>
          <p className="mt-1 text-sm text-soil-700">Register as a farmer, business buyer, or consumer</p>
        </div>

        {error && (
          <div className="mb-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-soil-900 mb-1">Account Type</label>
            <select
              value={form.role_code}
              onChange={(e) => setForm({ ...form, role_code: e.target.value })}
              className="input-field"
            >
              {ROLE_OPTIONS.map((r) => (
                <option key={r.code} value={r.code}>{r.label}</option>
              ))}
            </select>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-soil-900 mb-1">Full Name</label>
              <input
                type="text"
                required
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-soil-900 mb-1">Mobile (+91)</label>
              <input
                type="text"
                placeholder="9876543210"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                className="input-field"
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-soil-900 mb-1">Email Address</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="input-field"
            />
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-soil-900 mb-1">State</label>
              <select
                value={form.state}
                onChange={(e) => setForm({ ...form, state: e.target.value })}
                className="input-field"
              >
                <option value="MH">Maharashtra</option>
                <option value="PB">Punjab</option>
                <option value="AP">Andhra Pradesh</option>
                <option value="KA">Karnataka</option>
                <option value="GJ">Gujarat</option>
                <option value="TN">Tamil Nadu</option>
                <option value="DL">Delhi</option>
                <option value="UP">Uttar Pradesh</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-soil-900 mb-1">City / District</label>
              <input
                type="text"
                value={form.city}
                onChange={(e) => setForm({ ...form, city: e.target.value })}
                className="input-field"
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-soil-900 mb-1">Password (min 8 chars)</label>
            <input
              type="password"
              required
              minLength={8}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="input-field"
            />
          </div>
          <button type="submit" disabled={isLoading} className="btn-primary w-full py-2.5">
            {isLoading ? 'Creating Account...' : 'Create Account'}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-soil-700">
          Already registered?{' '}
          <Link to="/login" className="font-medium text-forest-600 hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
