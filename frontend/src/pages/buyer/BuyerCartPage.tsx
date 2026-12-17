import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { ShoppingCart, Trash2 } from 'lucide-react';
import { api } from '../../services/api';
import type { ShoppingCart as CartType } from '../../types';
import { formatINR } from '../../utils/format';
import { EmptyState } from '../../components/EmptyState';

export function BuyerCartPage() {
  const qc = useQueryClient();
  const navigate = useNavigate();
  const [address, setAddress] = useState({ city: 'Pune', state: 'MH', pincode: '411001', address_line1: 'Market Yard' });
  const [msg, setMsg] = useState('');

  const { data: cart } = useQuery({
    queryKey: ['cart'],
    queryFn: async () => (await api.get<CartType>('/cart/')).data,
  });

  const removeItem = async (itemId: number) => {
    await api.delete(`/cart/items/${itemId}/`);
    qc.invalidateQueries({ queryKey: ['cart'] });
  };

  const placeOrder = async () => {
    setMsg('');
    try {
      const res = await api.post('/orders/', { shipping_address: address });
      qc.invalidateQueries({ queryKey: ['cart'] });
      qc.invalidateQueries({ queryKey: ['buyer-orders'] });
      setMsg(`Order ${res.data.order_number} placed! Redirecting to orders...`);
      setTimeout(() => navigate('/buyer/orders'), 800);
    } catch (err: any) {
      setMsg(err?.response?.data?.error?.message || 'Unable to place order.');
    }
  };

  if (!cart || cart.items.length === 0) {
    return (
      <EmptyState
        icon={ShoppingCart}
        title="Your shopping cart is empty"
        description="Browse fresh agricultural produce and add items to place an order."
      />
    );
  }

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-soil-900">Shopping Cart & Checkout</h1>
      {msg && <div className="rounded-md bg-forest-50 border border-forest-200 px-4 py-2 text-sm text-forest-800">{msg}</div>}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 card overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr>
                <th className="table-header">Product</th>
                <th className="table-header">Qty</th>
                <th className="table-header">Unit Price</th>
                <th className="table-header">Total</th>
                <th className="table-header"></th>
              </tr>
            </thead>
            <tbody>
              {cart.items.map((item) => (
                <tr key={item.id}>
                  <td className="table-cell font-medium">{item.product_name}<div className="text-xs text-soil-700">{item.farmer_name}</div></td>
                  <td className="table-cell">{Number(item.quantity)} {item.unit}</td>
                  <td className="table-cell">{formatINR(item.unit_price_inr)}</td>
                  <td className="table-cell font-semibold">{formatINR(item.line_total)}</td>
                  <td className="table-cell">
                    <button onClick={() => removeItem(item.id)} className="text-red-700 hover:text-red-900">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card p-5 space-y-4">
          <h2 className="font-semibold text-soil-900">Order Summary</h2>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between"><span>Subtotal</span><span>{formatINR(cart.subtotal_inr)}</span></div>
            <div className="flex justify-between"><span>Platform Fee (3.5%)</span><span>{formatINR(cart.platform_fee_inr)}</span></div>
            <div className="flex justify-between"><span>Delivery Charge</span><span>{formatINR(cart.delivery_charge_inr)}</span></div>
            <div className="flex justify-between"><span>GST</span><span>{formatINR(cart.gst_inr)}</span></div>
            <div className="border-t border-beige-200 pt-2 flex justify-between font-bold text-base">
              <span>Total</span><span className="text-forest-700">{formatINR(cart.total_inr)}</span>
            </div>
          </div>
          <div className="space-y-2 pt-2">
            <input placeholder="Address" value={address.address_line1} onChange={(e) => setAddress({ ...address, address_line1: e.target.value })} className="input-field" />
            <div className="grid grid-cols-2 gap-2">
              <input placeholder="City" value={address.city} onChange={(e) => setAddress({ ...address, city: e.target.value })} className="input-field" />
              <input placeholder="Pincode" value={address.pincode} onChange={(e) => setAddress({ ...address, pincode: e.target.value })} className="input-field" />
            </div>
          </div>
          <button onClick={placeOrder} className="btn-primary w-full py-2.5">Place Order & Reserve Stock</button>
        </div>
      </div>
    </div>
  );
}
