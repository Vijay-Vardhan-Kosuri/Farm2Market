import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { api, getApiErrorMessage } from '../../services/api';
import type { Bid, PaginatedResponse } from '../../types';
import { formatINR } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function BuyerBidsPage() {
  const qc = useQueryClient();
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null);
  const { data } = useQuery({
    queryKey: ['buyer-bids'],
    queryFn: async () => (await api.get<PaginatedResponse<Bid>>('/bids/')).data,
  });

  const confirmCounter = async (id: number) => {
    setFeedback(null);
    try {
      const res = await api.post(`/bids/${id}/confirm-counter/`);
      setFeedback({ type: 'ok', msg: `Counter-offer accepted! Order ${res.data.order_number} created.` });
      qc.invalidateQueries({ queryKey: ['buyer-bids'] });
      qc.invalidateQueries({ queryKey: ['buyer-orders'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, 'Unable to confirm counter-offer.') });
    }
  };

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-soil-900">My Bids & Negotiations</h1>
      {feedback && (
        <div className={`rounded-md px-4 py-2 text-sm border ${feedback.type === 'ok' ? 'bg-forest-50 border-forest-200 text-forest-800' : 'bg-red-50 border-red-200 text-red-800'}`}>
          {feedback.msg}
        </div>
      )}
      <div className="space-y-3">
        {(data?.results ?? []).map((b) => (
          <div key={b.id} className="card p-4 flex items-center justify-between">
            <div>
              <div className="flex items-center gap-2">
                <span className="font-semibold">{b.product_name}</span>
                <StatusBadge status={b.status} />
              </div>
              <p className="text-xs text-soil-700 mt-1">
                {b.farmer_name} • Qty: {Number(b.requested_quantity)} {b.product_unit} • Your Offer: {formatINR(b.proposed_price_inr)}
                {b.counter_price_inr && <> • Counter: <strong>{formatINR(b.counter_price_inr)}</strong></>}
              </p>
            </div>
            {b.status === 'COUNTERED' && (
              <button onClick={() => confirmCounter(b.id)} className="btn-primary text-xs">
                Accept Counter-Offer
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
