import { useQuery } from '@tanstack/react-query';
import { BadgeCheck, MapPin, Star, Tractor } from 'lucide-react';
import { api } from '../services/api';
import type { FarmerDirectoryItem, PaginatedResponse } from '../types';

export function FarmersDirectoryPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['farmers-directory'],
    queryFn: async () => (await api.get<PaginatedResponse<FarmerDirectoryItem>>('/farmers/directory/')).data,
  });

  const farmers = data?.results ?? [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-soil-900">Verified Farmer Directory</h1>
        <p className="text-sm text-soil-700">Connect directly with verified agricultural producers across India.</p>
      </div>

      {isLoading ? (
        <div className="card p-8 text-sm">Loading verified farmers...</div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {farmers.map((f) => (
            <div key={f.id} className="card p-5 space-y-3">
              <div className="flex items-start justify-between">
                <div className="rounded-md bg-forest-50 p-2 text-forest-600">
                  <Tractor className="h-5 w-5" />
                </div>
                <span className="badge bg-forest-100 text-forest-700 gap-1">
                  <BadgeCheck className="h-3 w-3" /> Verified
                </span>
              </div>
              <div>
                <h3 className="text-base font-bold text-soil-900">{f.farm_display_name}</h3>
                <p className="text-xs text-soil-700">{f.full_name} • {f.experience_years} yrs experience</p>
              </div>
              <p className="text-xs text-soil-700 line-clamp-2">{f.bio}</p>
              <div className="pt-3 border-t border-beige-200 flex items-center justify-between text-xs">
                <span className="inline-flex items-center gap-1 text-soil-700">
                  <MapPin className="h-3.5 w-3.5" /> {f.city}, {f.state}
                </span>
                <span className="inline-flex items-center gap-1 font-semibold text-soil-900">
                  <Star className="h-3.5 w-3.5 text-harvest-500 fill-harvest-500" />
                  {Number(f.rating_avg).toFixed(1)} ({f.total_reviews})
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
