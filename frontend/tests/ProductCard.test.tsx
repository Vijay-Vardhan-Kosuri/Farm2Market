import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import { ProductCard } from '../src/components/ProductCard';
import type { Product } from '../src/types';

const mockProduct: Product = {
  id: 1,
  farmer: 1,
  farmer_name: 'Sahyadri Organic Farms',
  farmer_rating: '4.80',
  category: 1,
  category_name: 'Vegetables',
  category_slug: 'vegetables',
  name: 'Nashik Red Onions',
  slug: 'nashik-red-onions',
  variety: 'Garva Summer',
  description: 'Fresh onions',
  unit: 'quintal',
  price_inr: '2250.00',
  minimum_order_quantity: '5.00',
  freshness_info: 'Freshly harvested',
  quality_grade: 'A_PLUS',
  certification_info: 'NPOP Organic',
  origin_state: 'MH',
  origin_district: 'Nashik',
  is_organic: true,
  is_negotiable: true,
  is_featured: true,
  approval_status: 'APPROVED',
  available_quantity: '150.00',
  images: [],
  created_at: '2026-12-01T00:00:00Z',
};

describe('ProductCard', () => {
  it('renders product details, farmer name, organic badge, and INR price', () => {
    render(
      <MemoryRouter>
        <ProductCard product={mockProduct} />
      </MemoryRouter>
    );
    expect(screen.getByText('Nashik Red Onions')).toBeInTheDocument();
    expect(screen.getByText('Organic')).toBeInTheDocument();
    expect(screen.getByText('Grade A+')).toBeInTheDocument();
    expect(screen.getByText('Sahyadri Organic Farms')).toBeInTheDocument();
    expect(screen.getByText(/2,250/)).toBeInTheDocument();
  });
});
