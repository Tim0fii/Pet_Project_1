# Technical Debt

---

## TD-001 — No database migrations (HIGH)

**Problem:** Schema is created via `db.create_all()` on startup. Cannot handle column changes without data loss.

**Fix:** Add `Flask-Migrate` (Alembic under the hood), run `flask db migrate` to version the schema.

**Effort:** ~2 hours

---

## TD-002 — SQLite in production (HIGH)

**Problem:** SQLite has a single write lock — cannot handle concurrent writes at scale.

**Fix:** Set `DATABASE_URL=postgresql://...` in `.env` — the app switches automatically, no code change needed.

**Effort:** ~1 hour (mostly infrastructure)

---

## TD-003 — No rate limiting on /login (MEDIUM)

**Problem:** Login endpoint accepts unlimited requests — vulnerable to brute force and DoS.

**Fix:** Add `Flask-Limiter`, limit to 5 requests/minute per IP on `POST /login`, return `429 Too Many Requests`.

**Effort:** ~1 hour

---

## TD-004 — No pagination on list endpoints (LOW → HIGH at scale)

**Problem:** `GET /api/v1/products` returns all products in one query. Will degrade with large catalogs.

**Fix:** Add `?page=1&per_page=20` params, use SQLAlchemy `.paginate()`, return `{"items": [], "total": N, "page": 1}`.

**Effort:** ~2 hours

---

## TD-005 — Flask-Login returns 302 instead of 401 (MEDIUM)

**Problem:** Flask-Login redirects unauthenticated requests to `/login` with HTTP 302
by default. This affects API endpoints when the client does not send
`Accept: application/json`. Four tests currently fail because of this:

| Test | Expected | Got |
|------|----------|-----|
| `test_api_users_unauthenticated_returns_401` | 401 | 302 |
| `test_api_products_post_unauthenticated_returns_401` | 401 | 302 |
| `test_cart_requires_auth` | 401 | 302 |
| `test_orders_requires_auth` | 401 | 302 |

**Root cause:** Flask-Login's default `unauthorized_handler` fires before our
`@admin_required` decorator and does not distinguish between browser clients
(expect redirect) and API clients (expect 401 JSON).

**Fix:** Override `unauthorized_handler` in `extensions.py`

**Effort:** ~30 minutes