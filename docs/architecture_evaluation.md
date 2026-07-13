# Architecture Evaluation

Three realistic scenarios evaluated against the current architecture.

---

## Scenario 1: Traffic Spike (10× normal load)

**What happens:**
Every request hits `SELECT * FROM products` with no caching. SQLite blocks on concurrent writes. Single Gunicorn worker becomes a bottleneck.

**Risk:** HIGH — response times degrade, cart/checkout may fail under load.

**Mitigations:**

| Now | Later |
|-----|-------|
| Increase Gunicorn workers: `--workers 4` | Add Redis cache on `GET /api/v1/products` (TTL 60s) |
| `Cache-Control: max-age=60` headers | Migrate to PostgreSQL with connection pooling |

---

## Scenario 2: Database Unavailable

**What happens:**
`GET /ready` returns `{"status": "not ready"}` with HTTP 503 ✅
All page requests fail with 500 — our error handler returns a clean JSON/HTML error, not a raw traceback ✅

**Risk:** MEDIUM — app keeps accepting requests and failing. No circuit breaker.

**Mitigations:**

| Now | Later |
|-----|-------|
| `/ready` already returns 503 ✅ | Circuit breaker pattern (`pybreaker`) |
| Clean error page shown to user ✅ | Automatic container restart (Docker restart policy) ✅ |

**Demo:** stop the DB → hit `/ready` → see 503. Hit any page → see clean error, no traceback.

---

## Scenario 3: Brute Force Login Attack

**What happens:**
No rate limiting — all requests are processed. `pbkdf2:sha256` hashing is intentionally slow (~100ms per check), so ~10 req/sec max per worker. Strong default admin password set via env var.

**Risk:** MEDIUM — DoS risk on the login endpoint. Account compromise if weak password is used.

**Mitigations:**

| Now | Later |
|-----|-------|
| Strong password required via `ADMIN_PASSWORD` env var | Add `Flask-Limiter`: 5 attempts/minute on `/login` |
| Passwords never stored in plain text ✅ | Account lockout after N failures |
| Secrets not committed to repo ✅ | HTTPS via reverse proxy (nginx/Caddy) |

---

## Summary

| Scenario | Risk | Current state | Priority |
|----------|------|---------------|----------|
| Traffic spike | HIGH | No cache, single worker | 1 |
| DB unavailable | MEDIUM | /ready + error handlers work | 2 |
| Brute force login | MEDIUM | No rate limiting | 2 |

