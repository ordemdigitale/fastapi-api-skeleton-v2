"""
Product domain model and schemas.

SQLModel lets a single library define both the database table and the API
schemas, but mixing them into one class tends to leak DB-only fields (like
`id` or `created_at`) into request bodies. To keep things clean and
maintainable we follow a common, explicit pattern:

    ProductBase     -> fields shared by every representation
    Product         -> the actual DB table (ProductBase + id/timestamps)
    ProductCreate   -> request body for POST
    ProductUpdate   -> request body for PATCH (all fields optional)
    ProductRead     -> response body (safe to expose to clients)

This mirrors the layout recommended in SQLModel's own documentation for
non-trivial apps, and scales cleanly as more fields/relationships are added.
"""
from datetime import datetime
from decimal import Decimal

from pydantic import ConfigDict
from sqlmodel import Field, SQLModel


class ProductBase(SQLModel):
    name: str = Field(index=True, max_length=255, description="Product display name")
    description: str | None = Field(default=None, max_length=2000)
    sku: str = Field(index=True, unique=True, max_length=64, description="Stock keeping unit")
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2, description="Unit price")
    quantity_in_stock: int = Field(default=0, ge=0)
    is_active: bool = Field(default=True)


class Product(ProductBase, table=True):
    """Database table definition."""

    __tablename__ = "products"

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class ProductCreate(ProductBase):
    """Payload accepted on `POST /products`."""


class ProductUpdate(SQLModel):
    """
    Payload accepted on `PATCH /products/{id}`.

    Every field is optional so clients can send a partial update.
    """

    name: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    sku: str | None = Field(default=None, max_length=64)
    price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    quantity_in_stock: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class ProductRead(ProductBase):
    """Shape returned to API clients."""

    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductPage(SQLModel):
    """Paginated list response wrapper."""

    items: list[ProductRead]
    total: int
    page: int
    page_size: int
