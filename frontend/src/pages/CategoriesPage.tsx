import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ArrowRight, Wheat } from 'lucide-react';
import { api } from '../services/api';
import type { Category, PaginatedResponse } from '../types';

export function CategoriesPage() {
  const { data } = useQuery({
    queryKey: ['categories'],
    queryFn: async () => (await api.get<PaginatedResponse<Category>>('/products/categories/?page_size=20')).data,
  });

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <h1 className="text-2xl font-bold text-soil-900 mb-2">Agricultural Categories</h1>
      <p className="text-sm text-soil-700 mb-6">Explore produce categories across cereals, pulses, spices, fruits, and vegetables.</p>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {(data?.results ?? []).map((cat) => (
          <Link key={cat.id} to={`/products?category=${cat.slug}`} className="card p-5 hover:border-forest-500 transition-colors flex flex-col">
            <div className="inline-flex w-fit rounded-md bg-olive-100 p-2 text-olive-600">
              <Wheat className="h-5 w-5" />
            </div>
            <h2 className="mt-3 text-base font-semibold text-soil-900">{cat.name}</h2>
            <p className="mt-1 text-xs text-soil-700 flex-1">{cat.description}</p>
            <span className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-forest-600">
              Browse listings <ArrowRight className="h-3.5 w-3.5" />
            </span>
          </Link>
        ))}
      </div>
    </div>
  );
}
