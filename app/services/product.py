"""
Product service layer.

Business rules that go beyond a plain CRUD operation live here (e.g.
uniqueness checks, stock validation). Keeping this separate from
`app.crud.product` means the endpoint stays thin, and the rules are unit
testable without spinning up FastAPI at all.
"""
from sqlmodel import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.crud.product import product as product_crud
from app.models.product import Product, ProductCreate, ProductUpdate


def create_product(session: Session, *, data: ProductCreate) -> Product:
    if product_crud.get_by_sku(session, sku=data.sku):
        raise ConflictError(f"A product with SKU '{data.sku}' already exists.")
    return product_crud.create(session, obj_in=data)


def get_product_or_404(session: Session, *, product_id: int) -> Product:
    db_product = product_crud.get(session, product_id)
    if db_product is None:
        raise NotFoundError(f"Product {product_id} was not found.")
    return db_product


def list_products(
    session: Session, *, page: int, page_size: int
) -> tuple[list[Product], int]:
    offset = (page - 1) * page_size
    return product_crud.list(session, offset=offset, limit=page_size)


def update_product(
    session: Session, *, product_id: int, data: ProductUpdate
) -> Product:
    db_product = get_product_or_404(session, product_id=product_id)

    if data.sku and data.sku != db_product.sku:
        existing = product_crud.get_by_sku(session, sku=data.sku)
        if existing is not None:
            raise ConflictError(f"A product with SKU '{data.sku}' already exists.")

    return product_crud.update(session, db_obj=db_product, obj_in=data)


def delete_product(session: Session, *, product_id: int) -> None:
    db_product = get_product_or_404(session, product_id=product_id)
    product_crud.delete(session, db_obj=db_product)
