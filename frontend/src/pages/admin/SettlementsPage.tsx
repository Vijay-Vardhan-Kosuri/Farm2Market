import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, getApiErrorMessage } from '../../services/api';
import { formatINR } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function SettlementsPage() {
  const qc = useQueryClient();
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null);
  const { data } = useQuery({
    queryKey: ['admin-settlements'],
    queryFn: async () => (await api.get('/settlements/?page_size=50')).data,
  });

  const payout = async (id: number) => {
    setFeedback(null);
    try {
      const res = await api.post(`/settlements/${id}/payout/`, { notes: 'Processed by Finance Manager' });
      setFeedback({ type: 'ok', msg: `Settlement marked paid (UTR: ${res.data.payout_utr}).` });
      qc.invalidateQueries({ queryKey: ['admin-settlements'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, 'Unable to process settlement payout.') });
    }
  };

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-soil-900">Farmer Settlements & Payouts</h1>
      {feedback && (
        <div className={`rounded-md px-4 py-2 text-sm border ${feedback.type === 'ok' ? 'bg-forest-50 border-forest-200 text-forest-800' : 'bg-red-50 border-red-200 text-red-800'}`}>
          {feedback.msg}
        </div>
      )}
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Reference</th>
              <th className="table-header">Farmer</th>
              <th className="table-header">Order #</th>
              <th className="table-header">Gross</th>
              <th className="table-header">Commission</th>
              <th className="table-header">Net Payable</th>
              <th className="table-header">Status</th>
              <th className="table-header">Action</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((s: any) => (
              <tr key={s.id}>
                <td className="table-cell font-mono text-xs">{s.settlement_reference}</td>
                <td className="table-cell">{s.farmer_name}</td>
                <td className="table-cell font-mono text-xs">{s.order_number}</td>
                <td className="table-cell">{formatINR(s.gross_amount_inr)}</td>
                <td className="table-cell">{formatINR(s.commission_amount_inr)}</td>
                <td className="table-cell font-bold text-forest-700">{formatINR(s.net_payable_inr)}</td>
                <td className="table-cell"><StatusBadge status={s.status} /></td>
                <td className="table-cell">
                  {s.status !== 'SETTLED' && (
                    <button onClick={() => payout(s.id)} className="btn-primary text-xs py-1">Mark Settled</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
