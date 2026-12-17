import { Link } from 'react-router-dom';
import { Sprout } from 'lucide-react';

export function Footer() {
  return (
    <footer className="border-t border-beige-200 bg-forest-800 text-beige-200">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid gap-8 md:grid-cols-4">
          <div>
            <div className="flex items-center gap-2 text-lg font-bold text-beige-50">
              <Sprout className="h-5 w-5 text-harvest-400" />
              <span>Farm2Market</span>
            </div>
            <p className="mt-3 text-sm text-beige-300">
              Direct farmer-to-buyer agricultural commerce platform for India. Transparent pricing, quality inspection, competitive auctions, and reliable settlements in INR.
            </p>
          </div>
          <div>
            <h3 className="text-sm font-semibold uppercase tracking-wider text-beige-50">Marketplace</h3>
            <ul className="mt-3 space-y-2 text-sm">
              <li><Link to="/products" className="hover:text-white">Browse Produce</Link></li>
              <li><Link to="/categories" className="hover:text-white">Crop Categories</Link></li>
              <li><Link to="/auctions" className="hover:text-white">Live Auctions</Link></li>
              <li><Link to="/farmers" className="hover:text-white">Verified Farmers</Link></li>
            </ul>
          </div>
          <div>
            <h3 className="text-sm font-semibold uppercase tracking-wider text-beige-50">Platform</h3>
            <ul className="mt-3 space-y-2 text-sm">
              <li><Link to="/how-it-works" className="hover:text-white">How It Works</Link></li>
              <li><Link to="/about" className="hover:text-white">About Us</Link></li>
              <li><Link to="/contact" className="hover:text-white">Contact Support</Link></li>
            </ul>
          </div>
          <div>
            <h3 className="text-sm font-semibold uppercase tracking-wider text-beige-50">Trust & Safety</h3>
            <p className="mt-3 text-sm text-beige-300">
              Sandbox mode active for demonstration payments. No card numbers, CVVs, or UPI PINs are stored on Farm2Market.
            </p>
          </div>
        </div>
        <div className="mt-8 border-t border-forest-700 pt-6 text-center text-xs text-beige-300">
          © {new Date().getFullYear()} Farm2Market Agricultural Marketplace Pvt. Ltd. All amounts in INR (₹).
        </div>
      </div>
    </footer>
  );
}
