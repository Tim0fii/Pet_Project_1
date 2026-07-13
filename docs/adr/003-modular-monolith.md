# ADR-003: Modular Monolith over Microservices

**Date:** 03-05-2026
**Status:** Accepted

## Decision

We chose **Option 1 — Modular Monolith** (Week 8 requirement).

## Why

- Team of 4–5 students, ~10 week timeline — microservices add too much operational overhead
- Cart and Orders share a transaction boundary — splitting them would require distributed transactions (Saga pattern), which is complex
- Module boundaries are already clean: each layer (controller/service/repository) is isolated and could be extracted into a separate service later

## Module boundaries

```
controllers/  ←→  services/  ←→  repositories/  ←→  models/
   (HTTP)       (business)       (data access)    (entities)
```

Each service only talks to its own repository. No service directly queries another service's tables.

## What we gave up

- Cannot scale individual modules independently (e.g., scale only the product catalog)
- A crash in one module can affect the whole app

## Migration path

If scale requires it later:
1. Extract `ProductService` → separate catalog microservice (read-heavy, easy to cache)
2. Extract `OrderService + PaymentService` → orders microservice
3. Use a message queue (e.g., RabbitMQ) for Cart → Order events
