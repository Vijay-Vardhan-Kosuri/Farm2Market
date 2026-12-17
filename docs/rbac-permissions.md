# RBAC Permission Matrix

All 14 roles are enforced **on the backend** via `apps.rbac.permissions.HasRBACPermission`, `IsSuperAdmin`, and object-level ownership checks. Frontend route guards are purely UX conveniences.

| Role Code | Scope | Restricted Assignment |
|---|---|---|
| `SUPER_ADMIN` | Complete system control, RBAC management, restricted role assignment, audit logs | Yes (Super Admin only) |
| `PLATFORM_ADMIN` | Marketplace moderation, buyer/farmer verification, disputes, analytics | Yes (Super Admin only) |
| `AGRICULTURAL_OFFICER` | Verify farmer profiles, farms, documents, agricultural certifications | No |
| `QUALITY_INSPECTOR` | Inspect produce, assign grades (A+/A/B/C), submit locked quality reports | No |
| `LOGISTICS_MANAGER` | Create shipments, assign delivery partners, monitor transport | No |
| `DELIVERY_PARTNER` | View assigned shipments, update transit/delivery status, proof of delivery | No |
| `CUSTOMER_SUPPORT` | Manage support tickets, escalate and resolve disputes | No |
| `FINANCE_MANAGER` | Review payments, process refunds, approve & pay farmer settlements, reconciliation | No |
| `FARMER` | Own farm, products, inventory, bids, auctions, orders, settlements, analytics | No |
| `INDIVIDUAL_BUYER` | Browse, cart, direct bids, auctions, orders, payments, reviews, disputes | No |
| `RETAILER` | Same as buyer + B2B business profile & procurement requests | No |
| `WHOLESALER` | Same as buyer + bulk procurement & competitive auctions | No |
| `DISTRIBUTOR` | Same as buyer + shipment monitoring (`logistics.view_all`) | No |
| `RESTAURANT` | Same as buyer + recurring procurement requests | No |
