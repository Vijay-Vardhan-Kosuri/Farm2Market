import { useQuery } from '@tanstack/react-query';
import {
  AlertCircle,
  BadgeCheck,
  Gavel,
  IndianRupee,
  ShoppingBag,
  Sprout,
  Users,
} from 'lucide-react';
import { api } from '../../services/api';
import { formatINR } from '../../utils/format';

export function AdminOverviewPage() {
  const { data } = useQuery({
    queryKey: ['admin-analytics'],
    queryFn: async () => (await api.get('/analytics/admin/')).data,
  });

  const kpis = [
    { label: 'Total Users', value: data?.total_users ?? 0, icon: Users },
    { label: 'Verified Farmers', value: data?.verified_farmers ?? 0, icon: BadgeCheck },
    { label: 'Pending Verifications', value: data?.pending_farmer_verifications ?? 0, icon: AlertCircle },
    { label: 'Active Listings', value: data?.active_listings ?? 0, icon: Sprout },
    { label: 'Live Auctions', value: data?.live_auctions ?? 0, icon: Gavel },
    { label: 'Total Orders', value: data?.total_orders ?? 0, icon: ShoppingBag },
    { label: 'GMV (INR)', value: formatINR(data?.gmv_inr), icon: IndianRupee },
    { label: 'Platform Revenue', value: formatINR(data?.platform_revenue_inr), icon: IndianRupee },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">Platform Operations Overview</h1>
        <p className="text-sm text-soil-700">Real-time agricultural marketplace metrics from backend APIs.</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map((k) => {
          const Icon = k.icon;
          return (
            <div key={k.label} className="card p-4">
              <div className="flex items-center justify-between text-xs text-olive-600 font-medium">
                <span>{k.label}</span>
                <Icon className="h-4 w-4 text-forest-600" />
              </div>
              <div className="mt-2 text-xl font-bold text-soil-900">{k.value}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
