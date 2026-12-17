# Farm2Market System Architecture

Farm2Market follows a modular, layered service architecture separating the React/TypeScript SPA from a domain-driven Django REST Framework + Channels backend.

## Backend Domain Apps (`backend/apps/`)

- `core`: Abstract base models (`TimestampedModel`, `SoftDeleteModel`), Indian state/unit constants, validators, structured exception handling, pagination, healthcheck, seed command.
- `accounts`: Custom email-based `User`, JWT authentication with refresh rotation & blacklisting, email verification, password reset, login history, session management, account suspension.
- `rbac`: 14 platform roles, 40 granular permissions, role-permission mappings, user-role assignments, immutable assignment history, DRF `HasRBACPermission` & `IsSuperAdmin` enforcement.
- `farmers` & `farms`: Farmer KYC profiles, document uploads, Agricultural Officer verification workflow, land/irrigation/soil records, crop history.
- `buyers`: Individual & B2B buyer profiles (Retailer, Wholesaler, Distributor, Restaurant), GSTIN/FSSAI verification, delivery addresses.
- `products`: 10 agricultural categories, product listings, images, variants, saved & recently viewed products, search/filtering/sorting.
- `inventory`: Atomic stock tracking (`select_for_update`), harvest batches, reservation/release/deduction ledger, DB `CheckConstraint` preventing negative or over-reserved stock.
- `quality`: Quality inspection requests, moisture/purity/residue reports, grade assignment (A+/A/B/C), locked approved reports, certification records.
- `bidding`: Direct buyer-initiated bids, farmer counter-offers, negotiation history, recurring bulk procurement requests.
- `auctions`: Time-bound competitive auctions with row-level locking, late-bid prevention, idempotent closure, automatic order generation, Channels WebSocket consumer.
- `carts` & `orders`: Multi-product shopping cart, INR charge calculation (platform fee, delivery, GST), transactional order placement, invoice generation, fulfilment state machine.
- `payments` & `settlements`: Sandbox payment gateway abstraction, idempotent verification/webhooks, refund workflow, commission configuration, farmer settlement payout tracking, financial reconciliation.
- `logistics`: Shipments, delivery partner assignment, real-time tracking events, proof of delivery.
- `notifications`: In-app & WebSocket notifications with per-user preferences.
- `reviews`: Verified-purchase ratings and dynamic farmer reputation scoring.
- `support` & `disputes`: Support tickets with escalation, product/payment/delivery disputes linked to refund approvals.
- `analytics`: Real-time Farmer, Buyer, and Admin dashboards driven by database aggregations.
- `audit`: Automatic `SecurityAuditMiddleware` logging 401/403 security events and API mutations.
