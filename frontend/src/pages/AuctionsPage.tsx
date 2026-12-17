import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Clock, Gavel, Trophy } from 'lucide-react';
import { api } from '../services/api';
import type { Auction, PaginatedResponse } from '../types';
import { formatDateTime, formatINR } from '../utils/format';
import { StatusBadge } from '../components/StatusBadge';
import { useAuthStore } from '../store/authStore';

export function AuctionsPage() {
  const user = useAuthStore((s) => s.user);
  const queryClient = useQueryClient();
  const [bidAmounts, setBidAmounts] = useState<Record<number, string>>({});
  const [msg, setMsg] = useState<{ id: number; type: 'ok' | 'err'; text: string } | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ['auctions'],
    queryFn: async () => (await api.get<PaginatedResponse<Auction>>('/auctions/?page_size=20')).data,
    refetchInterval: 10000,
  });

  const handlePlaceBid = async (auction: Auction) => {
    const amount = bidAmounts[auction.id];
    if (!amount) return;
    setMsg(null);
    try {
      await api.post(`/auctions/${auction.id}/bids/`, { amount_inr: Number(amount) });
      setMsg({ id: auction.id, type: 'ok', text: `Bid of ${formatINR(amount)} placed successfully!` });
      setBidAmounts((prev) => ({ ...prev, [auction.id]: '' }));
      queryClient.invalidateQueries({ queryKey: ['auctions'] });
    } catch (err: any) {
      setMsg({
        id: auction.id,
        type: 'err',
        text: err?.response?.data?.error?.message || 'Bid rejected. Check minimum increment or buyer role.',
      });
    }
  };

  const auctions = data?.results ?? [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-soil-900 flex items-center gap-2">
          <Gavel className="h-6 w-6 text-harvest-600" /> Competitive Agricultural Auctions
        </h1>
        <p className="text-sm text-soil-700">
          Real-time lot bidding backed by transactional concurrency controls.
        </p>
      </div>

      {isLoading ? (
        <div className="card p-8 text-sm text-soil-700">Loading live auctions...</div>
      ) : (
        <div className="grid gap-6 md:grid-cols-2">
          {auctions.map((auction) => {
            const nextMin = auction.current_highest_bid_inr
              ? Number(auction.current_highest_bid_inr) + Number(auction.minimum_increment_inr)
              : Number(auction.starting_price_inr);
            return (
              <div key={auction.id} className="card p-6 space-y-4">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-medium uppercase tracking-wide text-olive-600">
                      {auction.farmer_name} • {auction.product_name}
                    </p>
                    <h2 className="mt-1 text-lg font-bold text-soil-900">{auction.title}</h2>
                  </div>
                  <StatusBadge status={auction.status} />
                </div>

                <div className="grid grid-cols-3 gap-3 rounded-md bg-beige-100 p-3 text-xs">
                  <div>
                    <span className="text-soil-700">Lot Quantity</span>
                    <div className="mt-0.5 text-sm font-semibold">{Number(auction.quantity)} {auction.unit}</div>
                  </div>
                  <div>
                    <span className="text-soil-700">Current Highest</span>
                    <div className="mt-0.5 text-sm font-bold text-forest-700">
                      {auction.current_highest_bid_inr ? formatINR(auction.current_highest_bid_inr) : formatINR(auction.starting_price_inr)}
                    </div>
                  </div>
                  <div>
                    <span className="text-soil-700">Min Increment</span>
                    <div className="mt-0.5 text-sm font-semibold">{formatINR(auction.minimum_increment_inr)}</div>
                  </div>
                </div>

                <div className="flex items-center justify-between text-xs text-soil-700">
                  <span className="inline-flex items-center gap-1">
                    <Clock className="h-3.5 w-3.5" /> Ends: {formatDateTime(auction.end_time)}
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <Trophy className="h-3.5 w-3.5 text-harvest-500" />
                    {auction.winner_name ? `Leader: ${auction.winner_name}` : 'No bids yet'} ({auction.bid_count} bids)
                  </span>
                </div>

                {msg?.id === auction.id && (
                  <div className={`rounded px-3 py-2 text-xs ${msg.type === 'ok' ? 'bg-forest-50 text-forest-800 border border-forest-200' : 'bg-red-50 text-red-800 border border-red-200'}`}>
                    {msg.text}
                  </div>
                )}

                {auction.status === 'LIVE' && (
                  <div className="flex gap-2">
                    <input
                      type="number"
                      placeholder={`Min ${formatINR(nextMin)}`}
                      value={bidAmounts[auction.id] || ''}
                      onChange={(e) => setBidAmounts({ ...bidAmounts, [auction.id]: e.target.value })}
                      className="input-field flex-1"
                    />
                    <button
                      onClick={() => handlePlaceBid(auction)}
                      disabled={!user}
                      className="btn-accent"
                    >
                      Place Bid
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
