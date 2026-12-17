import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, getApiErrorMessage } from '../../services/api';
import type { Bid, PaginatedResponse } from '../../types';
import { formatINR } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function FarmerBidsPage() {
  const qc = useQueryClient();
  const [counterPrices, setCounterPrices] = useState<Record<number, string>>({});
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null);
  const { data } = useQuery({
    queryKey: ['farmer-bids'],
    queryFn: async () => (await api.get<PaginatedResponse<Bid>>('/bids/')).data,
  });

  const actionCall = async (id: number, endpoint: string, body: Record<string, unknown> = {}) => {
    setFeedback(null);
    if (endpoint === 'counter' && (!body.counter_price_inr || Number(body.counter_price_inr) <= 0)) {
      setFeedback({ type: 'err', msg: 'Please enter a valid counter-offer price in INR.' });
      return;
    }
    try {
      await api.post(`/bids/${id}/${endpoint}/`, body);
      setFeedback({
        type: 'ok',
        msg:
          endpoint === 'accept'
            ? 'Bid accepted and converted to an order!'
            : endpoint === 'counter'
            ? 'Counter-offer sent to the buyer.'
            : 'Bid rejected.',
      });
      qc.invalidateQueries({ queryKey: ['farmer-bids'] });
      qc.invalidateQueries({ queryKey: ['farmer-orders'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, `Failed to ${endpoint} bid.`) });
    }
  };

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">Bids & Negotiations</h1>
        <p className="text-sm text-soil-700">Accept, reject, or send counter-offers on buyer inquiries.</p>
      </div>
      {feedback && (
        <div
          className={`rounded-md px-4 py-2 text-sm border ${
            feedback.type === 'ok'
              ? 'bg-forest-50 border-forest-200 text-forest-800'
              : 'bg-red-50 border-red-200 text-red-800'
          }`}
        >
          {feedback.msg}
        </div>
      )}
      <div className="space-y-4">
        {(data?.results ?? []).map((bid) => (
          <div key={bid.id} className="card p-5 flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
            <div>
              <div className="flex items-center gap-2">
                <span className="font-semibold text-soil-900">{bid.product_name}</span>
                <StatusBadge status={bid.status} />
              </div>
              <p className="text-xs text-soil-700 mt-1">
                Buyer: <strong>{bid.buyer_name}</strong> • Qty: {Number(bid.requested_quantity)} {bid.product_unit} • Offered: <strong>{formatINR(bid.proposed_price_inr)}/{bid.product_unit}</strong>
                {bid.counter_price_inr && <> • Your Counter: <strong>{formatINR(bid.counter_price_inr)}</strong></>}
              </p>
              {bid.buyer_notes && <p className="text-xs text-olive-600 mt-1">"{bid.buyer_notes}"</p>}
            </div>
            {(bid.status === 'PENDING' || bid.status === 'COUNTERED') && (
              <div className="flex flex-wrap gap-2 items-center">
                <input
                  type="number"
                  placeholder="Counter ₹"
                  value={counterPrices[bid.id] || ''}
                  onChange={(e) => setCounterPrices({ ...counterPrices, [bid.id]: e.target.value })}
                  className="input-field w-28"
                />
                <button
                  onClick={() => actionCall(bid.id, 'counter', { counter_price_inr: Number(counterPrices[bid.id]) })}
                  className="btn-secondary text-xs"
                >
                  Counter
                </button>
                <button onClick={() => actionCall(bid.id, 'accept')} className="btn-primary text-xs">Accept</button>
                <button onClick={() => actionCall(bid.id, 'reject')} className="btn-secondary text-xs text-red-700">Reject</button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
