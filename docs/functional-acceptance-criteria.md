# Functional Acceptance Criteria (27 Scenarios)

1. Farmer Registration & Verification — `POST /auth/register/`, `PATCH /farmers/profile/`, `POST /farms/`, `POST /farmers/verification/{id}/decide/`
2. Buyer Registration & Business Verification — `POST /auth/register/`, `PATCH /buyers/business/`, `POST /buyers/verification/{id}/decide/`
3. Farmer Product Listing — `POST /products/` with initial stock
4. Quality Inspection & Approval — `POST /quality/inspections/`, `submit-report`, `POST /products/{id}/approve/`
5. Marketplace Discovery — `GET /products/?search=&category=&state=&quality_grade=&is_organic=`
6. Direct Purchase & Price Negotiation — `POST /bids/`, `counter`, `confirm-counter`, `accept`
7. Competitive Auctions — `POST /auctions/`, `bids`, `close` (atomic `select_for_update`)
8. Bulk Procurement — `POST /bids/procurement-requests/`
9. Shopping Cart & Order Generation — `POST /cart/items/`, `POST /orders/`
10. Inventory Reservation & Stock Management — `reserve_stock`, `release_stock`, `deduct_reserved_stock`
11. Payment Processing & Verification — `POST /payments/initiate/`, `verify` (idempotent)
12. Farmer Revenue & Settlement — `create_settlements_for_order`, `POST /settlements/{id}/payout/`
13. Order Fulfilment — `POST /orders/{id}/fulfilment/` (`PACKING`, `READY_FOR_PICKUP`)
14. Logistics Assignment & Tracking — `POST /shipments/`, `assign`, `update-status`
15. Delivery Confirmation & Completion — `POST /orders/{id}/confirm-receipt/`
16. Verified Reviews & Reputation — `POST /reviews/` updates farmer `rating_avg` & `reputation_score`
17. Refund & Dispute Management — `POST /disputes/`, `resolve`
18. Notifications & Preferences — `GET /notifications/`, `preferences/`, WebSocket consumer
19. Farmer & Buyer Analytics — `GET /analytics/farmer/`, `buyer/`
20. Quality & Certification Records — `POST /quality/certifications/`, `verify`
21. Marketplace Administration — `GET /analytics/admin/`, user suspend/activate, product moderation
22. Financial Reconciliation — `POST /settlements/reconciliations/`
23. Super Admin Management — `/rbac/roles/`, `/rbac/permissions/`, `/rbac/user-roles/`
24. Role & Resource-Level Access Control — Enforced backend-side on every endpoint
25. Security Monitoring & Audit Logging — `/audit/logs/`, `/audit/security-events/`
26. Concurrent Bidding & Inventory Integrity — Row-level locks + DB check constraints
27. End-to-End Marketplace Workflow — Covered by `test_scenario_27_e2e_marketplace.py`
