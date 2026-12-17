import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, getApiErrorMessage } from '../../services/api';
import type { Order, PaginatedResponse } from '../../types';
import { formatDate, formatINR } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function FarmerOrdersPage() {
  const qc = useQueryClient();
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null);
  const { data } = useQuery({
    queryKey: ['farmer-orders'],
    queryFn: async () => (await api.get<PaginatedResponse<Order>>('/orders/')).data,
  });

  const updateFulfilment = async (orderId: number, status: string) => {
    setFeedback(null);
    try {
      await api.post(`/orders/${orderId}/fulfilment/`, { status });
      setFeedback({ type: 'ok', msg: `Order status updated to ${status.replace(/_/g, ' ')}.` });
      qc.invalidateQueries({ queryKey: ['farmer-orders'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, 'Unable to update order fulfilment status.') });
    }
  };

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">Incoming Orders</h1>
        <p className="text-sm text-soil-700">Pack and prepare confirmed agricultural orders for pickup.</p>
      </div>
      {feedback && (
        <div className={`rounded-md px-4 py-2 text-sm border ${feedback.type === 'ok' ? 'bg-forest-50 border-forest-200 text-forest-800' : 'bg-red-50 border-red-200 text-red-800'}`}>
          {feedback.msg}
        </div>
      )}
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Order #</th>
              <th className="table-header">Buyer</th>
              <th className="table-header">Date</th>
              <th className="table-header">Total (INR)</th>
              <th className="table-header">Status</th>
              <th className="table-header">Action</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((o) => (
              <tr key={o.id}>
                <td className="table-cell font-mono text-xs">{o.order_number}</td>
                <td className="table-cell">{o.buyer_name}</td>
                <td className="table-cell">{formatDate(o.created_at)}</td>
                <td className="table-cell font-semibold">{formatINR(o.total_inr)}</td>
                <td className="table-cell"><StatusBadge status={o.status} /></td>
                <td className="table-cell space-x-2">
                  {o.status === 'CONFIRMED' && (
                    <button onClick={() => updateFulfilment(o.id, 'PACKING')} className="btn-secondary text-xs py-1">Start Packing</button>
                  )}
                  {o.status === 'PACKING' && (
                    <button onClick={() => updateFulfilment(o.id, 'READY_FOR_PICKUP')} className="btn-primary text-xs py-1">Ready for Pickup</button>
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
