import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Filter, Search } from 'lucide-react';
import { api } from '../services/api';
import type { Category, PaginatedResponse, Product } from '../types';
import { ProductCard } from '../components/ProductCard';
import { EmptyState } from '../components/EmptyState';

export function BrowseProductsPage() {
  const [searchParams] = useSearchParams();
  const [search, setSearch] = useState(searchParams.get('q') || '');
  const [category, setCategory] = useState(searchParams.get('category') || '');
  const [state, setState] = useState('');
  const [grade, setGrade] = useState('');
  const [organicOnly, setOrganicOnly] = useState(false);
  const [ordering, setOrdering] = useState('-created_at');

  const { data: categoriesData } = useQuery({
    queryKey: ['categories'],
    queryFn: async () => (await api.get<PaginatedResponse<Category>>('/products/categories/?page_size=20')).data,
  });

  const { data: productsData, isLoading } = useQuery({
    queryKey: ['products', { search, category, state, grade, organicOnly, ordering }],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (search) params.set('search', search);
      if (category) params.set('category', category);
      if (state) params.set('state', state);
      if (grade) params.set('quality_grade', grade);
      if (organicOnly) params.set('is_organic', 'true');
      if (ordering) params.set('ordering', ordering);
      return (await api.get<PaginatedResponse<Product>>(`/products/?${params.toString()}`)).data;
    },
  });

  const products = productsData?.results ?? [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-soil-900">Agricultural Marketplace</h1>
        <p className="text-sm text-soil-700">
          {productsData?.count ?? 0} verified lots available for direct purchase, bulk procurement, and negotiation.
        </p>
      </div>

      {/* Filters */}
      <div className="card p-4 mb-6">
        <div className="grid gap-3 md:grid-cols-6">
          <div className="relative md:col-span-2">
            <Search className="h-4 w-4 absolute left-3 top-2.5 text-olive-500" />
            <input
              type="text"
              placeholder="Search crop, variety, district, farmer..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="input-field pl-9"
            />
          </div>
          <select value={category} onChange={(e) => setCategory(e.target.value)} className="input-field">
            <option value="">All Categories</option>
            {(categoriesData?.results ?? []).map((c) => (
              <option key={c.slug} value={c.slug}>{c.name}</option>
            ))}
          </select>
          <select value={state} onChange={(e) => setState(e.target.value)} className="input-field">
            <option value="">All States</option>
            <option value="MH">Maharashtra</option>
            <option value="PB">Punjab</option>
            <option value="AP">Andhra Pradesh</option>
            <option value="KA">Karnataka</option>
            <option value="GJ">Gujarat</option>
            <option value="TN">Tamil Nadu</option>
            <option value="MP">Madhya Pradesh</option>
          </select>
          <select value={grade} onChange={(e) => setGrade(e.target.value)} className="input-field">
            <option value="">All Grades</option>
            <option value="A_PLUS">Grade A+</option>
            <option value="A">Grade A</option>
            <option value="B">Grade B</option>
            <option value="C">Grade C</option>
          </select>
          <select value={ordering} onChange={(e) => setOrdering(e.target.value)} className="input-field">
            <option value="-created_at">Newest First</option>
            <option value="price_inr">Price: Low to High</option>
            <option value="-price_inr">Price: High to Low</option>
          </select>
        </div>
        <div className="mt-3 flex items-center justify-between text-sm">
          <label className="inline-flex items-center gap-2 text-soil-900 cursor-pointer">
            <input
              type="checkbox"
              checked={organicOnly}
              onChange={(e) => setOrganicOnly(e.target.checked)}
              className="rounded border-beige-300 text-forest-600 focus:ring-forest-500"
            />
            Certified Organic Only
          </label>
          <button
            onClick={() => {
              setSearch('');
              setCategory('');
              setState('');
              setGrade('');
              setOrganicOnly(false);
              setOrdering('-created_at');
            }}
            className="inline-flex items-center gap-1 text-xs font-medium text-forest-600 hover:text-forest-700"
          >
            <Filter className="h-3.5 w-3.5" /> Reset Filters
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="card h-72 animate-pulse bg-beige-200" />
          ))}
        </div>
      ) : products.length === 0 ? (
        <EmptyState
          title="No matching produce found"
          description="Try broadening your search criteria or clearing selected filters."
        />
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </div>
  );
}
