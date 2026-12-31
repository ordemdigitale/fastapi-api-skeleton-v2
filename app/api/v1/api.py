"""
Aggregates all v1 endpoint routers into a single APIRouter.

Adding a new resource (e.g. `orders`) later means: create
`app/api/v1/endpoints/order.py`, then add one `include_router` line below.
The version prefix itself is applied once in `app.main`, keeping versioning
a one-place concern.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import product

api_router = APIRouter()
api_router.include_router(product.router)
