export interface User {
  id: number;
  public_id: string;
  email: string;
  phone?: string;
  full_name: string;
  account_status: 'ACTIVE' | 'PENDING_VERIFICATION' | 'SUSPENDED' | 'DEACTIVATED';
  is_email_verified: boolean;
  state: string;
  city: string;
  pincode: string;
  roles: string[];
  permissions: string[];
  created_at: string;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  description: string;
  display_order: number;
}

export interface Product {
  id: number;
  farmer: number;
  farmer_name: string;
  farmer_rating: string;
  category: number;
  category_name: string;
  category_slug: string;
  name: string;
  slug: string;
  variety: string;
  description: string;
  unit: string;
  price_inr: string;
  minimum_order_quantity: string;
  harvest_date?: string;
  freshness_info: string;
  quality_grade: string;
  certification_info: string;
  origin_state: string;
  origin_district: string;
  is_organic: boolean;
  is_negotiable: boolean;
  is_featured: boolean;
  approval_status: string;
  available_quantity: string;
  images: { id: number; image_url: string; alt_text: string; is_primary: boolean }[];
  created_at: string;
}

export interface FarmerDirectoryItem {
  id: number;
  full_name: string;
  state: string;
  city: string;
  farm_display_name: string;
  bio: string;
  experience_years: number;
  verification_status: string;
  rating_avg: string;
  total_reviews: number;
  reputation_score: string;
}

export interface Auction {
  id: number;
  farmer: number;
  farmer_name: string;
  product: number;
  product_name: string;
  title: string;
  quantity: string;
  unit: string;
  starting_price_inr: string;
  minimum_increment_inr: string;
  current_highest_bid_inr: string | null;
  winner_name: string;
  start_time: string;
  end_time: string;
  status: 'SCHEDULED' | 'LIVE' | 'CLOSED' | 'CANCELLED';
  winning_order_id: number | null;
  bid_count: number;
}

export interface Bid {
  id: number;
  buyer: number;
  buyer_name: string;
  product: number;
  product_name: string;
  product_unit: string;
  farmer_name: string;
  requested_quantity: string;
  proposed_price_inr: string;
  counter_price_inr: string | null;
  agreed_price_inr: string | null;
  status: string;
  buyer_notes: string;
  farmer_notes: string;
  created_at: string;
}

export interface CartItem {
  id: number;
  product: number;
  product_name: string;
  unit: string;
  unit_price_inr: string;
  farmer_name: string;
  quantity: string;
  line_total: string;
}

export interface ShoppingCart {
  id: number;
  items: CartItem[];
  subtotal_inr: string;
  platform_fee_inr: string;
  delivery_charge_inr: string;
  gst_inr: string;
  total_inr: string;
}

export interface Order {
  id: number;
  order_number: string;
  buyer: number;
  buyer_name: string;
  status: string;
  source_type: string;
  subtotal_inr: string;
  platform_fee_inr: string;
  delivery_charge_inr: string;
  gst_inr: string;
  total_inr: string;
  items: {
    id: number;
    product_name: string;
    farmer_name: string;
    unit: string;
    quantity: string;
    unit_price_inr: string;
    line_total_inr: string;
  }[];
  invoice?: {
    invoice_number: string;
    total_inr: string;
  };
  created_at: string;
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  category: string;
  reference_id: string;
  is_read: boolean;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  page_size: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
