import { useQuery } from '@tanstack/react-query';
import { api } from '../../services/api';
import { formatDate, formatINR } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function FarmerSettlementsPage() {
  const { data } = useQuery({
    queryKey: ['farmer-settlements'],
    queryFn: async () => (await api.get('/settlements/')).data,
  });

  const rows = data?.results ?? [];

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">Revenue & Settlements</h1>
        <p className="text-sm text-soil-700">Track net payable earnings after platform commission and deductions.</p>
      </div>
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Reference</th>
              <th className="table-header">Order #</th>
              <th className="table-header">Gross</th>
              <th className="table-header">Commission</th>
              <th className="table-header">Net Payable</th>
              <th className="table-header">UTR</th>
              <th className="table-header">Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((s: any) => (
              <tr key={s.id}>
                <td className="table-cell font-mono text-xs">{s.settlement_reference}</td>
                <td className="table-cell font-mono text-xs">{s.order_number}</td>
                <td className="table-cell">{formatINR(s.gross_amount_inr)}</td>
                <td className="table-cell text-red-700">-{formatINR(s.commission_amount_inr)}</td>
                <td className="table-cell font-bold text-forest-700">{formatINR(s.net_payable_inr)}</td>
                <td className="table-cell font-mono text-xs">{s.payout_utr || '—'}</td>
                <td className="table-cell"><StatusBadge status={s.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
