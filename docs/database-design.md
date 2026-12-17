# Database Design

Farm2Market uses a normalized relational schema (MySQL 8+ in Docker/CI, SQLite fallback in zero-setup local dev). All tables use the `f2m_` prefix.

## Core Entities (40+ Tables)

- **Auth & RBAC**: `f2m_users`, `f2m_email_verification_tokens`, `f2m_password_reset_tokens`, `f2m_login_history`, `f2m_user_sessions`, `f2m_roles`, `f2m_permissions`, `f2m_role_permissions`, `f2m_user_roles`, `f2m_role_assignment_history`
- **Farmers & Buyers**: `f2m_farmer_profiles`, `f2m_farmer_documents`, `f2m_farm_details`, `f2m_crop_history`, `f2m_buyer_profiles`, `f2m_business_profiles`, `f2m_business_addresses`
- **Catalog & Inventory**: `f2m_categories`, `f2m_products`, `f2m_product_images`, `f2m_product_variants`, `f2m_product_listings`, `f2m_saved_products`, `f2m_recently_viewed_products`, `f2m_inventory`, `f2m_harvest_batches`, `f2m_inventory_movements`
- **Quality**: `f2m_quality_inspections`, `f2m_quality_reports`, `f2m_certification_records`
- **Trading**: `f2m_bids`, `f2m_bid_history`, `f2m_procurement_requests`, `f2m_auctions`, `f2m_auction_participants`, `f2m_auction_bids`
- **Orders & Finance**: `f2m_shopping_carts`, `f2m_cart_items`, `f2m_orders`, `f2m_order_items`, `f2m_invoices`, `f2m_payments`, `f2m_payment_transactions`, `f2m_refunds`, `f2m_commissions`, `f2m_settlements`, `f2m_financial_reconciliations`
- **Logistics & Ops**: `f2m_shipments`, `f2m_delivery_assignments`, `f2m_delivery_tracking`, `f2m_notifications`, `f2m_notification_preferences`, `f2m_reviews`, `f2m_support_tickets`, `f2m_ticket_messages`, `f2m_disputes`, `f2m_audit_logs`, `f2m_security_events`

## Integrity Guarantees

- `f2m_inventory`: Check constraints enforce `total_quantity >= 0`, `reserved_quantity >= 0`, and `reserved_quantity <= total_quantity`.
- `f2m_payment_transactions`: Unique `idempotency_key` prevents duplicate financial transactions on repeated callbacks.
- `f2m_settlements`: Unique `(order, farmer)` prevents duplicate payouts.
- `f2m_reviews`: Unique `(buyer, order, product)` enforces verified-purchase single review.
