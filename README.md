# Product Service — FastAPI + SQLModel Boilerplate

A small, opinionated FastAPI boilerplate demonstrating one fully fleshed-out,
versioned resource (`Product`). The structure is deliberately layered so it
scales to many resources without turning into spaghetti.

## Why this structure?

```
app/
├── main.py                  # App factory, middleware, lifespan, health check
├── core/
│   ├── config.py            # Settings (env-driven, cached)
│   ├── database.py          # Engine + session dependency
│   └── exceptions.py        # Domain exceptions -> HTTP responses
├── models/
│   └── product.py           # SQLModel table + Create/Update/Read schemas
├── crud/
│   ├── base.py               # Generic CRUD (get/list/create/update/delete)
│   └── product.py            # Product-specific queries (e.g. get_by_sku)
├── services/
│   └── product.py            # Business rules (uniqueness, 404s, etc.)
└── api/
    ├── deps.py                # Shared dependencies (session, pagination)
    └── v1/
        ├── api.py             # Aggregates all v1 routers
        └── endpoints/
            └── product.py     # HTTP layer only — thin, testable

tests/
├── conftest.py               # In-memory SQLite + TestClient fixtures
└── test_product.py
```

**The rule of thumb:** each layer only talks to the layer directly below it.

- **Endpoints** (`api/v1/endpoints/`) handle HTTP — status codes, request/response
  shapes — nothing else.
- **Services** (`services/`) hold business rules (e.g. "SKU must be unique").
  They raise plain Python exceptions (`NotFoundError`, `ConflictError`), so
  they're testable without ever touching FastAPI.
- **CRUD** (`crud/`) is pure data access. `CRUDBase` is generic so adding a
  new resource means writing a 3-line subclass, not copy-pasting queries.
- **Models** (`models/`) define the SQLModel table *and* the API schemas
  (`Create` / `Update` / `Read`) side-by-side, since a field added to the
  table almost always needs a matching schema change.

### Why separate `Create`/`Update`/`Read` from the table model?

SQLModel lets you use one class for both the DB table and the API schema,
but that leaks internal fields (`id`, `created_at`) into request bodies and
makes partial updates awkward. Splitting them (a pattern SQLModel's own docs
recommend for non-trivial apps) keeps request validation, DB schema, and
response shape independently evolvable.

## Versioning

Routes live under `/api/v1/...`. Adding a `v2` later is additive: create
`app/api/v2/`, mount it in `main.py` alongside `v1` — nothing in `v1` has to
change, so existing clients keep working.

## Running locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

uvicorn app.main:app --reload
```

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

Tables are auto-created on startup against the SQLite file configured in
`.env`. For production, replace `init_db()` in `app/core/database.py` with
proper Alembic migrations and point `DATABASE_URL` at Postgres/MySQL.

## Running tests

```bash
pytest -v
```

Tests spin up an isolated in-memory SQLite database per test via
`tests/conftest.py`, so they don't touch your local `app.db` and run fully
in parallel-safe isolation.

## Linting

```bash
ruff check .
```

## Example requests

```bash
# Create
curl -X POST localhost:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{"name": "Wireless Mouse", "sku": "WM-1001", "price": "19.99", "quantity_in_stock": 50}'

# List (paginated)
curl "localhost:8000/api/v1/products?page=1&page_size=20"

# Get one
curl localhost:8000/api/v1/products/1

# Partial update
curl -X PATCH localhost:8000/api/v1/products/1 \
  -H "Content-Type: application/json" \
  -d '{"quantity_in_stock": 5}'

# Delete
curl -X DELETE localhost:8000/api/v1/products/1
```

## Extending with a new resource

1. `app/models/order.py` — `OrderBase`, `Order(table=True)`, `OrderCreate`, `OrderUpdate`, `OrderRead`.
2. `app/crud/order.py` — `class CRUDOrder(CRUDBase[Order, OrderCreate, OrderUpdate])`.
3. `app/services/order.py` — business rules.
4. `app/api/v1/endpoints/order.py` — thin router.
5. One line in `app/api/v1/api.py`: `api_router.include_router(order.router)`.
