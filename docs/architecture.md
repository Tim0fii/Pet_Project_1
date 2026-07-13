# Architecture

## Overview

Three-tier web application: browser → Flask backend → SQLite/PostgreSQL database.

## Container Diagram

```
[ Browser ]
     |  HTTP / REST /api/v1/*
     v
[ Flask Application ]
  ├── controllers/   — HTTP routing, HTML pages (Jinja2)
  ├── api/v1/        — JSON REST endpoints
  ├── services/      — business logic
  ├── repositories/  — database queries
  └── models/        — SQLAlchemy entities
     |  SQLAlchemy ORM
     v
[ SQLite (dev) / PostgreSQL (prod) ]
  Tables: users, products, carts, cart_items,
          orders, order_items, payments
```

## Layer Responsibilities

| Layer | Location | Does |
|-------|----------|------|
| Controllers | `app/controllers/` | Parse HTTP requests, render HTML, flash messages |
| API | `app/api/v1/` | Return JSON, set status codes (200/201/401/403/422) |
| Services | `app/services/` | Business rules, validation, transactions |
| Repositories | `app/repositories/` | DB queries, one class per entity |
| Models | `app/models/` | SQLAlchemy table definitions |

## Data Model

```
users ──────┬──── carts ──── cart_items ──── products
            │                                   |
            └──── orders ── order_items ─────────┘
                     │
                  payments
```

## Security

- Passwords hashed with `pbkdf2:sha256` (Werkzeug)
- `@admin_required` decorator returns `401` if not logged in, `403` if not admin
- All secrets loaded from environment variables — never hardcoded
- API and HTML routes share the same auth layer

## API Versioning

All REST endpoints prefixed with `/api/v1/`.
Future breaking changes would use `/api/v2/` while keeping v1 active.
