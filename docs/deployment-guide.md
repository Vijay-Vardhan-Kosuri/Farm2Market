# Deployment Guide

## Docker Compose

1. Copy `.env.example` to `.env` and set strong secrets.
2. Start services:
   ```bash
   docker compose up -d --build
   ```
3. Backend API runs on port `8000` (Daphne ASGI for HTTP + WebSockets), Frontend on port `5173`, MySQL 8 on `3306`, Redis 7 on `6379`.

## GitHub Actions CI/CD

Workflow: `.github/workflows/ci.yml`
Runs on pushes and pull requests to `main` and `develop`:
- MySQL 8.0 and Redis 7 service containers
- Ruff backend linting & Bandit security scanning
- Django checks, migrations, and Pytest with coverage
- Frontend Vitest suite and Vite production build
- Coverage & dist artifact uploads
