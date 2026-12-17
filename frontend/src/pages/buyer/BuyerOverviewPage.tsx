import { useQuery } from '@tanstack/react-query';
import { Bookmark, Gavel, IndianRupee, ShoppingBag } from 'lucide-react';
import { api } from '../../services/api';
import { formatINR } from '../../utils/format';

export function BuyerOverviewPage() {
  const { data } = useQuery({
    queryKey: ['buyer-analytics'],
    queryFn: async () => (await api.get('/analytics/buyer/')).data,
  });

  const kpis = [
    { label: 'Total Orders', value: data?.total_orders ?? 0, icon: ShoppingBag },
    { label: 'Total Spending', value: formatINR(data?.total_spending_inr), icon: IndianRupee },
    { label: 'Active Bids', value: data?.active_bids ?? 0, icon: Gavel },
    { label: 'Saved Products', value: data?.saved_products ?? 0, icon: Bookmark },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">Buyer Overview</h1>
        <p className="text-sm text-soil-700">Track your procurement, bids, orders, and spending in INR.</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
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
