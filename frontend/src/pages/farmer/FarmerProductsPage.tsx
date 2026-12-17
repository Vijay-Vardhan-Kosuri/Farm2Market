import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Plus } from 'lucide-react';
import { api } from '../../services/api';
import type { Category, PaginatedResponse, Product } from '../../types';
import { formatINR, gradeLabel } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function FarmerProductsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [msg, setMsg] = useState('');
  const [form, setForm] = useState({
    name: '', variety: '', category: '', description: '', unit: 'quintal',
    price_inr: '', minimum_order_quantity: '1', initial_stock: '50',
    quality_grade: 'A', origin_state: 'MH', origin_district: 'Nashik', is_organic: false,
  });

  const { data } = useQuery({
    queryKey: ['farmer-products'],
    queryFn: async () => (await api.get<PaginatedResponse<Product>>('/products/my-products/')).data,
  });

  const { data: cats } = useQuery({
    queryKey: ['categories'],
    queryFn: async () => (await api.get<PaginatedResponse<Category>>('/products/categories/?page_size=20')).data,
  });

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    try {
      await api.post('/products/', {
        ...form,
        category: Number(form.category),
        price_inr: Number(form.price_inr),
        minimum_order_quantity: Number(form.minimum_order_quantity),
        initial_stock: Number(form.initial_stock),
      });
      setMsg('Product submitted for approval!');
      setShowForm(false);
      qc.invalidateQueries({ queryKey: ['farmer-products'] });
    } catch (err: any) {
      setMsg(err?.response?.data?.error?.message || 'Unable to create product listing.');
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-soil-900">My Farm Products</h1>
          <p className="text-sm text-soil-700">Manage produce listings, pricing, and stock availability.</p>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="btn-primary">
          <Plus className="h-4 w-4" /> Add Product
        </button>
      </div>

      {msg && <div className="rounded-md bg-forest-50 border border-forest-200 px-4 py-2 text-sm text-forest-800">{msg}</div>}

      {showForm && (
        <form onSubmit={handleCreate} className="card p-5 space-y-4">
          <h2 className="text-base font-semibold">New Agricultural Listing</h2>
          <div className="grid gap-3 sm:grid-cols-3">
            <input required placeholder="Product Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="input-field" />
            <input placeholder="Variety" value={form.variety} onChange={(e) => setForm({ ...form, variety: e.target.value })} className="input-field" />
            <select required value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="input-field">
              <option value="">Select Category</option>
              {(cats?.results ?? []).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            <input required type="number" placeholder="Price (INR)" value={form.price_inr} onChange={(e) => setForm({ ...form, price_inr: e.target.value })} className="input-field" />
            <select value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })} className="input-field">
              <option value="kg">Kilogram</option>
              <option value="quintal">Quintal</option>
              <option value="tonne">Metric Tonne</option>
              <option value="crate">Crate</option>
              <option value="litre">Litre</option>
            </select>
            <input required type="number" placeholder="Initial Stock" value={form.initial_stock} onChange={(e) => setForm({ ...form, initial_stock: e.target.value })} className="input-field" />
            <input required placeholder="District" value={form.origin_district} onChange={(e) => setForm({ ...form, origin_district: e.target.value })} className="input-field" />
            <select value={form.quality_grade} onChange={(e) => setForm({ ...form, quality_grade: e.target.value })} className="input-field">
              <option value="A_PLUS">Grade A+</option>
              <option value="A">Grade A</option>
              <option value="B">Grade B</option>
              <option value="C">Grade C</option>
            </select>
            <label className="inline-flex items-center gap-2 text-sm px-2">
              <input type="checkbox" checked={form.is_organic} onChange={(e) => setForm({ ...form, is_organic: e.target.checked })} />
              Organic Certified
            </label>
          </div>
          <textarea required placeholder="Describe crop freshness, harvest details, and storage..." value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field" rows={3} />
          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Submit Listing</button>
          </div>
        </form>
      )}

      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Product</th>
              <th className="table-header">Category</th>
              <th className="table-header">Price</th>
              <th className="table-header">Available</th>
              <th className="table-header">Grade</th>
              <th className="table-header">Status</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((p) => (
              <tr key={p.id}>
                <td className="table-cell font-medium">{p.name} <div className="text-xs text-soil-700">{p.variety}</div></td>
                <td className="table-cell">{p.category_name}</td>
                <td className="table-cell font-semibold">{formatINR(p.price_inr)} / {p.unit}</td>
                <td className="table-cell">{Number(p.available_quantity)} {p.unit}</td>
                <td className="table-cell">{gradeLabel(p.quality_grade)}</td>
                <td className="table-cell"><StatusBadge status={p.approval_status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
