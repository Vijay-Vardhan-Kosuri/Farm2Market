import { useQuery } from '@tanstack/react-query';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { AlertTriangle, Gavel, IndianRupee, PackageCheck, ShoppingBag, Sprout, Wallet } from 'lucide-react';
import { api } from '../../services/api';
import { formatINR } from '../../utils/format';

export function FarmerOverviewPage() {
  const { data } = useQuery({
    queryKey: ['farmer-analytics'],
    queryFn: async () => (await api.get('/analytics/farmer/')).data,
  });

  const kpis = [
    { label: 'Total Sales', value: formatINR(data?.total_sales_inr), icon: IndianRupee },
    { label: 'Active Listings', value: data?.active_listings ?? 0, icon: Sprout },
    { label: 'Pending Orders', value: data?.pending_orders ?? 0, icon: ShoppingBag },
    { label: 'Completed Orders', value: data?.completed_orders ?? 0, icon: PackageCheck },
    { label: 'Accepted Bids', value: data?.accepted_bids ?? 0, icon: Gavel },
    { label: 'Pending Settlements', value: formatINR(data?.pending_settlement_inr), icon: Wallet },
    { label: 'Completed Settlements', value: formatINR(data?.completed_settlement_inr), icon: IndianRupee },
    { label: 'Low Stock Alerts', value: data?.low_stock_products ?? 0, icon: AlertTriangle },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">Farmer Overview</h1>
        <p className="text-sm text-soil-700">Live sales, inventory, bid, and settlement metrics from your farm account.</p>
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

      <div className="card p-5">
        <h2 className="text-base font-semibold text-soil-900 mb-4">Revenue by Product (INR)</h2>
        {data?.revenue_by_product?.length ? (
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.revenue_by_product}>
                <CartesianGrid strokeDasharray="3 3" stroke="#EBE4D5" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip formatter={(val: number) => formatINR(val)} />
                <Bar dataKey="revenue" fill="#2F5233" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="text-sm text-soil-700 py-8 text-center">No completed sales data yet.</p>
        )}
      </div>
    </div>
  );
}
