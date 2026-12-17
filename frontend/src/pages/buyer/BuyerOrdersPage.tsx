import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, getApiErrorMessage } from '../../services/api';
import type { Order, PaginatedResponse } from '../../types';
import { formatDate, formatINR } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function BuyerOrdersPage() {
  const qc = useQueryClient();
  const [msg, setMsg] = useState('');
  const { data } = useQuery({
    queryKey: ['buyer-orders'],
    queryFn: async () => (await api.get<PaginatedResponse<Order>>('/orders/')).data,
  });

  const paySandbox = async (order: Order) => {
    setMsg('');
    try {
      const initRes = await api.post('/payments/initiate/', { order_id: order.id, payment_method: 'UPI' });
      const paymentId = initRes.data.id;
      await api.post('/payments/verify/', {
        payment_id: paymentId,
        idempotency_key: `UI-SBX-${order.order_number}-${paymentId}`,
        success: true,
      });
      setMsg(`Sandbox payment verified for ${order.order_number}!`);
      qc.invalidateQueries({ queryKey: ['buyer-orders'] });
    } catch (err: any) {
      setMsg(err?.response?.data?.error?.message || 'Payment failed.');
    }
  };

  const confirmReceipt = async (orderId: number) => {
    setMsg('');
    try {
      await api.post(`/orders/${orderId}/confirm-receipt/`);
      setMsg('Delivery receipt confirmed! Farmer settlement initiated.');
      qc.invalidateQueries({ queryKey: ['buyer-orders'] });
    } catch (err: any) {
      setMsg(getApiErrorMessage(err, 'Unable to confirm receipt.'));
    }
  };

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">My Orders</h1>
        <p className="text-sm text-soil-700">Complete sandbox payments, track fulfilment, and confirm deliveries.</p>
      </div>
      {msg && <div className="rounded-md bg-forest-50 border border-forest-200 px-4 py-2 text-sm text-forest-800">{msg}</div>}
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Order #</th>
              <th className="table-header">Source</th>
              <th className="table-header">Date</th>
              <th className="table-header">Total</th>
              <th className="table-header">Status</th>
              <th className="table-header">Actions</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((o) => (
              <tr key={o.id}>
                <td className="table-cell font-mono text-xs">{o.order_number}</td>
                <td className="table-cell text-xs">{o.source_type}</td>
                <td className="table-cell">{formatDate(o.created_at)}</td>
                <td className="table-cell font-semibold">{formatINR(o.total_inr)}</td>
                <td className="table-cell"><StatusBadge status={o.status} /></td>
                <td className="table-cell space-x-2">
                  {o.status === 'PENDING_PAYMENT' && (
                    <button onClick={() => paySandbox(o)} className="btn-accent text-xs py-1">Pay (Sandbox)</button>
                  )}
                  {(o.status === 'DELIVERED' || o.status === 'IN_TRANSIT') && (
                    <button onClick={() => confirmReceipt(o.id)} className="btn-primary text-xs py-1">Confirm Receipt</button>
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
