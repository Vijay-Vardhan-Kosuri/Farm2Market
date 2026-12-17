import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, getApiErrorMessage } from '../../services/api';
import { formatINR } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function DisputesPage() {
  const qc = useQueryClient();
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null);
  const { data } = useQuery({
    queryKey: ['disputes'],
    queryFn: async () => (await api.get('/disputes/?page_size=50')).data,
  });

  const resolve = async (id: number, approveRefund: boolean) => {
    setFeedback(null);
    try {
      await api.post(`/disputes/${id}/resolve/`, {
        approve_refund: approveRefund,
        resolution_notes: approveRefund ? 'Refund approved after review.' : 'Claim rejected after review.',
      });
      setFeedback({ type: 'ok', msg: approveRefund ? 'Dispute resolved with refund approved.' : 'Dispute rejected.' });
      qc.invalidateQueries({ queryKey: ['disputes'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, 'Unable to resolve dispute.') });
    }
  };

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-soil-900">Disputes & Support Escalations</h1>
      {feedback && (
        <div className={`rounded-md px-4 py-2 text-sm border ${feedback.type === 'ok' ? 'bg-forest-50 border-forest-200 text-forest-800' : 'bg-red-50 border-red-200 text-red-800'}`}>
          {feedback.msg}
        </div>
      )}
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Dispute #</th>
              <th className="table-header">Order #</th>
              <th className="table-header">Type</th>
              <th className="table-header">Claimed</th>
              <th className="table-header">Status</th>
              <th className="table-header">Action</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((d: any) => (
              <tr key={d.id}>
                <td className="table-cell font-mono text-xs">{d.dispute_number}</td>
                <td className="table-cell font-mono text-xs">{d.order_number}</td>
                <td className="table-cell text-xs">{d.dispute_type.replace(/_/g, ' ')}</td>
                <td className="table-cell">{formatINR(d.claimed_refund_inr)}</td>
                <td className="table-cell"><StatusBadge status={d.status} /></td>
                <td className="table-cell space-x-2">
                  {!d.status.startsWith('RESOLVED') && (
                    <>
                      <button onClick={() => resolve(d.id, true)} className="btn-primary text-xs py-1">Approve Refund</button>
                      <button onClick={() => resolve(d.id, false)} className="btn-secondary text-xs py-1">Reject</button>
                    </>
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
