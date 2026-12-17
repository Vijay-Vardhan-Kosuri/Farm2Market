# Farm2Market — Direct Farmer-to-Buyer Agricultural Marketplace

Farm2Market is a full-stack digital agricultural commerce platform connecting verified Indian farmers directly with individual buyers, retailers, wholesalers, distributors, and restaurants. All transactions operate in **INR (₹)**.

## Technology Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Zustand, TanStack Query, React Router, Axios, React Hook Form, Zod, Recharts, Lucide React, Socket.IO Client
- **Backend**: Python, Django 5.1, Django REST Framework, Django Channels (WebSockets), Simple JWT (refresh rotation & blacklisting), Celery, Redis, Django Filters, OpenAPI / Swagger (`drf-spectacular`)
- **Database**: MySQL 8+ (Docker & CI) with SQLite fallback for zero-setup local development; Redis for caching, Channels, and Celery
- **Testing**: Pytest, Pytest-Django, Coverage.py, Factory Boy, Vitest, React Testing Library, Playwright
- **DevOps**: Docker, Docker Compose, GitHub Actions (`.github/workflows/ci.yml`)

## Quick Start (Local Development)

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements\dev.txt
python manage.py migrate
python manage.py seed_farm2market
python manage.py runserver 8000
```

API Documentation (Swagger UI): `http://127.0.0.1:8000/api/docs/`

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Frontend UI: `http://localhost:5173`

### 3. Docker Compose (MySQL 8 + Redis + Daphne + Celery + Frontend)

```bash
cp .env.example .env
docker compose up --build
```

## Demo Accounts (Seeded Data)

All seeded demo accounts use password: **`Password@123`**

| Role | Email |
|---|---|
| Super Admin | `superadmin@farm2market.in` |
| Platform Admin | `admin@farm2market.in` |
| Agricultural Officer | `officer@farm2market.in` |
| Quality Inspector | `inspector@farm2market.in` |
| Logistics Manager | `logistics@farm2market.in` |
| Delivery Partner | `delivery@farm2market.in` |
| Customer Support | `support@farm2market.in` |
| Finance Manager | `finance@farm2market.in` |
| Farmer (Maharashtra) | `farmer.mh@farm2market.in` |
| Farmer (Punjab) | `farmer.pb@farm2market.in` |
| Farmer (Andhra Pradesh) | `farmer.ap@farm2market.in` |
| Individual Buyer | `buyer@farm2market.in` |
| Retailer | `retailer@farm2market.in` |
| Wholesaler | `wholesaler@farm2market.in` |
| Distributor | `distributor@farm2market.in` |
| Restaurant | `restaurant@farm2market.in` |

> **Note:** Payment processing uses a **sandbox simulation**. No real card numbers, CVVs, or UPI PINs are stored. All seeded records are mock demonstration data.

## Running Tests

```powershell
# Backend tests with coverage
cd backend
pytest --cov=apps --cov-report=term-missing

# Frontend tests
cd frontend
npm test
npm run build
```

## Documentation

See the `docs/` directory for architecture, database design, RBAC permission matrix, API documentation, workflows, security guidelines, and acceptance criteria.
