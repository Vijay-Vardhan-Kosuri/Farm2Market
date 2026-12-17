import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  ArrowRight,
  BadgeCheck,
  Gavel,
  ShieldCheck,
  Sprout,
  Truck,
  Wheat,
} from 'lucide-react';
import { api } from '../services/api';
import type { Category, PaginatedResponse, Product } from '../types';
import { ProductCard } from '../components/ProductCard';

export function HomePage() {
  const { data: productsData } = useQuery({
    queryKey: ['featured-products'],
    queryFn: async () => (await api.get<PaginatedResponse<Product>>('/products/?page_size=8')).data,
  });

  const { data: categoriesData } = useQuery({
    queryKey: ['categories'],
    queryFn: async () => (await api.get<PaginatedResponse<Category>>('/products/categories/?page_size=20')).data,
  });

  const products = productsData?.results ?? [];
  const categories = categoriesData?.results ?? [];

  return (
    <div>
      {/* Hero */}
      <section className="bg-forest-700 text-beige-50 border-b border-forest-800">
        <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8 lg:py-20">
          <div className="max-w-3xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-forest-600 px-3 py-1 text-xs font-medium text-beige-100 border border-forest-500">
              <Sprout className="h-3.5 w-3.5 text-harvest-400" />
              Direct Agricultural Trade Across India (INR)
            </span>
            <h1 className="mt-4 text-3xl sm:text-5xl font-bold tracking-tight text-white leading-tight">
              Connecting Verified Indian Farmers Directly With Buyers
            </h1>
            <p className="mt-4 text-base sm:text-lg text-beige-200 max-w-2xl">
              Buy farm-fresh cereals, pulses, vegetables, fruits, and spices with transparent pricing, quality inspection grades, competitive auctions, and protected settlements.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link to="/products" className="btn-accent px-6 py-2.5 text-base">
                Browse Marketplace <ArrowRight className="h-4 w-4" />
              </Link>
              <Link to="/auctions" className="btn-secondary bg-beige-50 text-forest-800 px-6 py-2.5 text-base">
                <Gavel className="h-4 w-4" /> Live Auctions
              </Link>
              <Link to="/register" className="inline-flex items-center justify-center rounded-md border border-beige-200/40 px-6 py-2.5 text-base font-medium text-beige-50 hover:bg-forest-600">
                Sell as a Farmer
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Value Props */}
      <section className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { icon: BadgeCheck, title: 'Verified Farmers', desc: 'Land & KYC documents reviewed by Agricultural Officers.' },
            { icon: ShieldCheck, title: 'Quality Graded', desc: 'Independent moisture, purity, and residue inspection reports.' },
            { icon: Gavel, title: 'Live Auctions & Bids', desc: 'Negotiate bulk pricing or win lots through atomic bidding.' },
            { icon: Truck, title: 'Tracked Logistics', desc: 'End-to-end pickup, transit tracking, and proof of delivery.' },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.title} className="card p-5">
                <div className="inline-flex rounded-md bg-forest-50 p-2 text-forest-600 border border-forest-100">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-3 text-sm font-semibold text-soil-900">{item.title}</h3>
                <p className="mt-1 text-xs text-soil-700 leading-relaxed">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Categories */}
      <section className="mx-auto max-w-7xl px-4 pb-12 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-5">
          <div>
            <h2 className="text-xl font-bold text-soil-900">Agricultural Categories</h2>
            <p className="text-sm text-soil-700">Direct sourcing across major Indian crop groups</p>
          </div>
          <Link to="/categories" className="text-sm font-medium text-forest-600 hover:text-forest-700 inline-flex items-center gap-1">
            View all <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        <div className="grid gap-3 grid-cols-2 sm:grid-cols-3 lg:grid-cols-5">
          {categories.slice(0, 10).map((cat) => (
            <Link
              key={cat.id}
              to={`/products?category=${cat.slug}`}
              className="card p-4 hover:border-forest-500 transition-colors flex items-center gap-3"
            >
              <Wheat className="h-5 w-5 text-olive-600 shrink-0" />
              <span className="text-sm font-medium text-soil-900 line-clamp-1">{cat.name}</span>
            </Link>
          ))}
        </div>
      </section>

      {/* Featured Produce */}
      <section className="mx-auto max-w-7xl px-4 pb-16 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-5">
          <div>
            <h2 className="text-xl font-bold text-soil-900">Fresh From Verified Farms</h2>
            <p className="text-sm text-soil-700">Quality-inspected lots ready for direct purchase or negotiation</p>
          </div>
          <Link to="/products" className="text-sm font-medium text-forest-600 hover:text-forest-700 inline-flex items-center gap-1">
            Explore marketplace <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      </section>
    </div>
  );
}
