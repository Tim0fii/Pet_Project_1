# ADR-001: Flask over FastAPI

**Date:** 03-05-2026
**Status:** Accepted

## Decision

We chose **Flask** as the backend framework.

## Why

- Flask-Login integrates directly with Flask sessions — simplest auth setup for an MPA
- Jinja2 template rendering is built in — no separate frontend server needed
- Team is more familiar with Flask than FastAPI
- Flask is more mature and has a larger ecosystem of extensions

## What we gave up

- No automatic OpenAPI/Swagger docs (FastAPI generates these for free)
- No async support by default (Flask is synchronous)

## When to revisit

If the frontend is migrated to a React/Vue SPA, FastAPI would be a better fit because it generates API docs automatically and handles async I/O better.
