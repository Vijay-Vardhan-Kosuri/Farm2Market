import { BrowserRouter, Route, Routes } from 'react-router-dom';
import {
  AlertTriangle,
  BadgeCheck,
  Bell,
  Gavel,
  LayoutDashboard,
  Shield,
  ShieldAlert,
  ShieldCheck,
  ShoppingBag,
  ShoppingCart,
  Sprout,
  Truck,
  Users,
  Wallet,
} from 'lucide-react';
import { PublicLayout } from './layouts/PublicLayout';
import { DashboardLayout, NavItem } from './layouts/DashboardLayout';
import { ProtectedRoute } from './permissions/ProtectedRoute';

import { HomePage } from './pages/HomePage';
import { BrowseProductsPage } from './pages/BrowseProductsPage';
import { ProductDetailPage } from './pages/ProductDetailPage';
import { AuctionsPage } from './pages/AuctionsPage';
import { FarmersDirectoryPage } from './pages/FarmersDirectoryPage';
import { CategoriesPage } from './pages/CategoriesPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { AboutPage, ContactPage, HowItWorksPage } from './pages/InfoPages';

import { FarmerOverviewPage } from './pages/farmer/FarmerOverviewPage';
import { FarmerProductsPage } from './pages/farmer/FarmerProductsPage';
import { FarmerBidsPage } from './pages/farmer/FarmerBidsPage';
import { FarmerOrdersPage } from './pages/farmer/FarmerOrdersPage';
import { FarmerSettlementsPage } from './pages/farmer/FarmerSettlementsPage';

import { BuyerOverviewPage } from './pages/buyer/BuyerOverviewPage';
import { BuyerCartPage } from './pages/buyer/BuyerCartPage';
import { BuyerOrdersPage } from './pages/buyer/BuyerOrdersPage';
import { BuyerBidsPage } from './pages/buyer/BuyerBidsPage';

import { AdminOverviewPage } from './pages/admin/AdminOverviewPage';
import { AdminUsersPage } from './pages/admin/AdminUsersPage';
import { AdminRolesPage } from './pages/admin/AdminRolesPage';
import { FarmerVerificationPage } from './pages/admin/FarmerVerificationPage';
import { QualityPage } from './pages/admin/QualityPage';
import { LogisticsPage } from './pages/admin/LogisticsPage';
import { SettlementsPage } from './pages/admin/SettlementsPage';
import { DisputesPage } from './pages/admin/DisputesPage';
import { AuditLogsPage } from './pages/admin/AuditLogsPage';
import { NotificationsPage } from './pages/shared/NotificationsPage';

const farmerNav: NavItem[] = [
  { label: 'Overview', to: '/farmer', icon: LayoutDashboard },
  { label: 'My Products', to: '/farmer/products', icon: Sprout },
  { label: 'Bids & Offers', to: '/farmer/bids', icon: Gavel },
  { label: 'Orders', to: '/farmer/orders', icon: ShoppingBag },
  { label: 'Settlements', to: '/farmer/settlements', icon: Wallet },
  { label: 'Notifications', to: '/farmer/notifications', icon: Bell },
];

const buyerNav: NavItem[] = [
  { label: 'Overview', to: '/buyer', icon: LayoutDashboard },
  { label: 'Shopping Cart', to: '/buyer/cart', icon: ShoppingCart },
  { label: 'Orders', to: '/buyer/orders', icon: ShoppingBag },
  { label: 'My Bids', to: '/buyer/bids', icon: Gavel },
  { label: 'Notifications', to: '/buyer/notifications', icon: Bell },
];

const adminNav: NavItem[] = [
  { label: 'Overview', to: '/admin', icon: LayoutDashboard },
  { label: 'Users', to: '/admin/users', icon: Users },
  { label: 'RBAC Roles', to: '/admin/roles', icon: Shield },
  { label: 'Farmer Verification', to: '/admin/farmer-verification', icon: BadgeCheck },
  { label: 'Quality Inspections', to: '/admin/quality', icon: ShieldCheck },
  { label: 'Logistics', to: '/admin/logistics', icon: Truck },
  { label: 'Settlements', to: '/admin/settlements', icon: Wallet },
  { label: 'Disputes', to: '/admin/disputes', icon: AlertTriangle },
  { label: 'Audit & Security', to: '/admin/audit', icon: ShieldAlert },
];

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public Pages */}
        <Route element={<PublicLayout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/products" element={<BrowseProductsPage />} />
          <Route path="/products/:id" element={<ProductDetailPage />} />
          <Route path="/categories" element={<CategoriesPage />} />
          <Route path="/auctions" element={<AuctionsPage />} />
          <Route path="/farmers" element={<FarmersDirectoryPage />} />
          <Route path="/how-it-works" element={<HowItWorksPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/contact" element={<ContactPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
        </Route>

        {/* Farmer Dashboard */}
        <Route
          path="/farmer"
          element={
            <ProtectedRoute allowedRoles={['FARMER']}>
              <DashboardLayout title="Farmer Portal" navItems={farmerNav} />
            </ProtectedRoute>
          }
        >
          <Route index element={<FarmerOverviewPage />} />
          <Route path="products" element={<FarmerProductsPage />} />
          <Route path="bids" element={<FarmerBidsPage />} />
          <Route path="orders" element={<FarmerOrdersPage />} />
          <Route path="settlements" element={<FarmerSettlementsPage />} />
          <Route path="notifications" element={<NotificationsPage />} />
        </Route>

        {/* Buyer Dashboard */}
        <Route
          path="/buyer"
          element={
            <ProtectedRoute allowedRoles={['INDIVIDUAL_BUYER', 'RETAILER', 'WHOLESALER', 'DISTRIBUTOR', 'RESTAURANT', 'FARMER']}>
              <DashboardLayout title="Buyer Portal" navItems={buyerNav} />
            </ProtectedRoute>
          }
        >
          <Route index element={<BuyerOverviewPage />} />
          <Route path="cart" element={<BuyerCartPage />} />
          <Route path="orders" element={<BuyerOrdersPage />} />
          <Route path="bids" element={<BuyerBidsPage />} />
          <Route path="notifications" element={<NotificationsPage />} />
        </Route>

        {/* Admin & Operations Dashboard */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute
              allowedRoles={[
                'SUPER_ADMIN', 'PLATFORM_ADMIN', 'AGRICULTURAL_OFFICER',
                'QUALITY_INSPECTOR', 'LOGISTICS_MANAGER', 'DELIVERY_PARTNER',
                'CUSTOMER_SUPPORT', 'FINANCE_MANAGER',
              ]}
            >
              <DashboardLayout title="Operations & Admin" navItems={adminNav} />
            </ProtectedRoute>
          }
        >
          <Route index element={<AdminOverviewPage />} />
          <Route path="users" element={<AdminUsersPage />} />
          <Route path="roles" element={<AdminRolesPage />} />
          <Route path="farmer-verification" element={<FarmerVerificationPage />} />
          <Route path="quality" element={<QualityPage />} />
          <Route path="logistics" element={<LogisticsPage />} />
          <Route path="settlements" element={<SettlementsPage />} />
          <Route path="disputes" element={<DisputesPage />} />
          <Route path="audit" element={<AuditLogsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
