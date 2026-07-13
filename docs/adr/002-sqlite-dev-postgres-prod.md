# ADR-002: SQLite for Development, PostgreSQL for Production

**Date:** 03-05-2026
**Status:** Accepted

## Decision

Use **SQLite** locally, switch to **PostgreSQL** in production via the `DATABASE_URL` env var — no code changes needed.

## Why SQLite for dev

- Zero setup — no server process, just a file (`instance/database.db`)
- Works inside Docker without a second container
- SQLAlchemy ORM abstracts the dialect — queries are identical on both databases

## Why PostgreSQL for production

- Handles concurrent writes properly (SQLite has a single write lock)
- Supports connection pooling
- Industry standard — easy to host on Render, Railway, Supabase

## How to switch

```bash
# .env
DATABASE_URL=postgresql://user:password@localhost:5432/shop
```

That's it — the app picks it up automatically on next start.

## What we accepted

SQLite does not enforce foreign keys by default. This is acceptable for development and demos but would be a problem in production with real data.
