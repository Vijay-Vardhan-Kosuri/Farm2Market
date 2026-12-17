import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  BadgeCheck,
  Bookmark,
  Calendar,
  Gavel,
  Leaf,
  MapPin,
  ShieldCheck,
  ShoppingCart,
  Star,
  Wheat,
} from 'lucide-react';
import { api, getApiErrorMessage } from '../services/api';
import type { Product } from '../types';
import { formatDate, formatINR, gradeLabel } from '../utils/format';
import { useAuthStore } from '../store/authStore';

export function ProductDetailPage() {
  const { id } = useParams();
  const user = useAuthStore((s) => s.user);
  const [qty, setQty] = useState('5');
  const [bidPrice, setBidPrice] = useState('');
  const [bidNotes, setBidNotes] = useState('');
  const [feedback, setFeedback] = useState<{ type: 'success' | 'error'; msg: string } | null>(null);

  const { data: product, isLoading } = useQuery({
    queryKey: ['product', id],
    queryFn: async () => (await api.get<Product>(`/products/${id}/`)).data,
    enabled: !!id,
  });

  if (isLoading) {
    return <div className="mx-auto max-w-6xl px-4 py-12 text-sm text-soil-700">Loading product details...</div>;
  }
  if (!product) {
    return <div className="mx-auto max-w-6xl px-4 py-12">Product not found.</div>;
  }

  const handleAddToCart = async () => {
    setFeedback(null);
    if (!user) {
      setFeedback({ type: 'error', msg: 'Please sign in to add items to your cart.' });
      return;
    }
    try {
      await api.post('/cart/items/', { product_id: product.id, quantity: Number(qty) });
      setFeedback({ type: 'success', msg: `Added ${qty} ${product.unit} of ${product.name} to your cart.` });
    } catch (err: any) {
      setFeedback({ type: 'error', msg: getApiErrorMessage(err, 'Unable to add item to cart.') });
    }
  };

  const handleSave = async () => {
    setFeedback(null);
    if (!user) {
      setFeedback({ type: 'error', msg: 'Please sign in to save products.' });
      return;
    }
    try {
      await api.post('/products/saved/', { product: product.id });
      setFeedback({ type: 'success', msg: 'Product saved to your wishlist.' });
    } catch (err: any) {
      setFeedback({ type: 'error', msg: getApiErrorMessage(err, 'Unable to save product.') });
    }
  };

  const handleBid = async (e: React.FormEvent) => {
    e.preventDefault();
    setFeedback(null);
    try {
      await api.post('/bids/', {
        product: product.id,
        requested_quantity: Number(qty),
        proposed_price_inr: Number(bidPrice),
        buyer_notes: bidNotes,
      });
      setFeedback({ type: 'success', msg: 'Direct price bid submitted to the farmer!' });
      setBidPrice('');
      setBidNotes('');
    } catch (err: any) {
      setFeedback({
        type: 'error',
        msg: getApiErrorMessage(err, 'Unable to submit bid. Ensure you are logged in with a buyer account.'),
      });
    }
  };

  return (
    <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="text-xs text-olive-600 mb-4">
        <Link to="/products" className="hover:underline">Marketplace</Link> / {product.category_name} / {product.name}
      </div>

      {feedback && (
        <div
          className={`mb-4 rounded-md px-4 py-3 text-sm border ${
            feedback.type === 'success'
              ? 'bg-forest-50 border-forest-200 text-forest-800'
              : 'bg-red-50 border-red-200 text-red-800'
          }`}
        >
          {feedback.msg}
        </div>
      )}

      <div className="grid gap-8 lg:grid-cols-2">
        <div className="card h-96 flex items-center justify-center bg-olive-100 overflow-hidden">
          {product.images?.[0]?.image_url ? (
            <img src={product.images[0].image_url} alt={product.name} className="h-full w-full object-cover" />
          ) : (
            <div className="flex flex-col items-center text-olive-600">
              <Wheat className="h-20 w-20" />
              <span className="mt-2 text-sm font-medium">{product.category_name}</span>
            </div>
          )}
        </div>

        <div className="space-y-5">
          <div>
            <div className="flex flex-wrap gap-2 mb-2">
              {product.is_organic && (
                <span className="badge bg-forest-600 text-beige-50 gap-1">
                  <Leaf className="h-3 w-3" /> Organic
                </span>
              )}
              <span className="badge bg-beige-200 text-soil-900">{gradeLabel(product.quality_grade)}</span>
              <span className="badge bg-olive-100 text-olive-600 gap-1">
                <ShieldCheck className="h-3 w-3" /> {product.certification_info || 'Quality Inspected'}
              </span>
            </div>
            <h1 className="text-2xl font-bold text-soil-900">{product.name}</h1>
            <p className="text-sm text-soil-700 mt-1">{product.variety}</p>
          </div>

          <div className="card p-4 bg-white">
            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-bold text-forest-700">{formatINR(product.price_inr)}</span>
              <span className="text-sm text-soil-700">per {product.unit}</span>
            </div>
            <div className="mt-3 grid grid-cols-2 gap-3 text-xs text-soil-700">
              <div>Available Stock: <strong>{Number(product.available_quantity)} {product.unit}</strong></div>
              <div>Min. Order Qty: <strong>{Number(product.minimum_order_quantity)} {product.unit}</strong></div>
              <div className="flex items-center gap-1"><Calendar className="h-3.5 w-3.5" /> Harvest: {formatDate(product.harvest_date)}</div>
              <div className="flex items-center gap-1"><MapPin className="h-3.5 w-3.5" /> {product.origin_district}, {product.origin_state}</div>
            </div>
          </div>

          <p className="text-sm text-soil-700 leading-relaxed">{product.description}</p>

          <div className="card p-4 flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-wider text-olive-600">Direct From Farmer</p>
              <p className="font-semibold text-soil-900 flex items-center gap-1.5">
                <BadgeCheck className="h-4 w-4 text-forest-600" /> {product.farmer_name}
              </p>
            </div>
            <div className="flex items-center gap-1 text-sm font-semibold text-soil-900">
              <Star className="h-4 w-4 text-harvest-500 fill-harvest-500" />
              {Number(product.farmer_rating || 0).toFixed(1)}
            </div>
          </div>

          <div className="flex gap-3">
            <input
              type="number"
              min="1"
              value={qty}
              onChange={(e) => setQty(e.target.value)}
              className="input-field w-28"
              aria-label="Quantity"
            />
            <button onClick={handleAddToCart} className="btn-primary flex-1">
              <ShoppingCart className="h-4 w-4" /> Add to Cart
            </button>
            <button onClick={handleSave} className="btn-secondary" title="Save Product">
              <Bookmark className="h-4 w-4" />
            </button>
          </div>

          {product.is_negotiable && (
            <form onSubmit={handleBid} className="card p-4 space-y-3 border-harvest-400/40">
              <h3 className="text-sm font-semibold text-soil-900 flex items-center gap-1.5">
                <Gavel className="h-4 w-4 text-harvest-600" /> Submit Direct Price Bid / Negotiation
              </h3>
              <div className="grid gap-3 sm:grid-cols-2">
                <input
                  type="number"
                  required
                  placeholder={`Proposed ₹ per ${product.unit}`}
                  value={bidPrice}
                  onChange={(e) => setBidPrice(e.target.value)}
                  className="input-field"
                />
                <input
                  type="text"
                  placeholder="Delivery or quality notes..."
                  value={bidNotes}
                  onChange={(e) => setBidNotes(e.target.value)}
                  className="input-field"
                />
              </div>
              <button type="submit" disabled={!user} className="btn-accent w-full">
                {user ? 'Send Direct Offer to Farmer' : 'Sign in to Submit Bid'}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}
