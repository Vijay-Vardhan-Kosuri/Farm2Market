import { Link } from 'react-router-dom';
import { BadgeCheck, Leaf, MapPin, Star, Wheat } from 'lucide-react';
import type { Product } from '../types';
import { formatINR, gradeLabel } from '../utils/format';

export function ProductCard({ product }: { product: Product }) {
  const primaryImage = product.images?.[0]?.image_url;

  return (
    <Link to={`/products/${product.id}`} className="card group overflow-hidden flex flex-col hover:border-forest-500 transition-colors">
      <div className="relative h-44 bg-olive-100 flex items-center justify-center overflow-hidden">
        {primaryImage ? (
          <img src={primaryImage} alt={product.name} className="h-full w-full object-cover" />
        ) : (
          <div className="flex flex-col items-center text-olive-600/70">
            <Wheat className="h-12 w-12" />
            <span className="mt-1 text-xs font-medium uppercase tracking-wide">{product.category_name}</span>
          </div>
        )}
        <div className="absolute top-2.5 left-2.5 flex gap-1.5">
          {product.is_organic && (
            <span className="badge bg-forest-600 text-beige-50 gap-1">
              <Leaf className="h-3 w-3" /> Organic
            </span>
          )}
          <span className="badge bg-beige-50 text-soil-900 border border-beige-300">
            {gradeLabel(product.quality_grade)}
          </span>
        </div>
      </div>

      <div className="p-4 flex flex-col flex-1">
        <p className="text-xs font-medium text-olive-600 uppercase tracking-wide">{product.category_name}</p>
        <h3 className="mt-1 text-base font-semibold text-soil-900 group-hover:text-forest-600 line-clamp-1">
          {product.name}
        </h3>
        {product.variety && <p className="text-xs text-soil-700">{product.variety}</p>}

        <div className="mt-3 flex items-baseline justify-between">
          <div>
            <span className="text-lg font-bold text-forest-700">{formatINR(product.price_inr)}</span>
            <span className="text-xs text-soil-700"> / {product.unit}</span>
          </div>
          <span className="text-xs text-olive-600">
            Avail: {Number(product.available_quantity)} {product.unit}
          </span>
        </div>

        <div className="mt-auto pt-3 border-t border-beige-200 flex items-center justify-between text-xs text-soil-700">
          <span className="inline-flex items-center gap-1 truncate">
            <BadgeCheck className="h-3.5 w-3.5 text-forest-500 shrink-0" />
            <span className="truncate">{product.farmer_name}</span>
          </span>
          <span className="inline-flex items-center gap-1 shrink-0">
            <Star className="h-3.5 w-3.5 text-harvest-500 fill-harvest-500" />
            {Number(product.farmer_rating || 0).toFixed(1)}
          </span>
        </div>
        <div className="mt-1.5 flex items-center gap-1 text-xs text-soil-700/80">
          <MapPin className="h-3 w-3" />
          {product.origin_district}, {product.origin_state}
        </div>
      </div>
    </Link>
  );
}
