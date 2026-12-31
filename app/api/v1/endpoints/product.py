"""
Product endpoints (API v1).

The router stays thin: it only handles HTTP concerns (status codes,
pagination wiring) and delegates all business logic to `app.services.product`.
"""
from fastapi import APIRouter, status

from app.api.deps import PaginationDep, SessionDep
from app.models.product import ProductCreate, ProductPage, ProductRead, ProductUpdate
from app.services import product as product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.post(
    "",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product",
)
def create_product(payload: ProductCreate, session: SessionDep) -> ProductRead:
    return product_service.create_product(session, data=payload)


@router.get(
    "",
    response_model=ProductPage,
    summary="List products (paginated)",
)
def list_products(session: SessionDep, pagination: PaginationDep) -> ProductPage:
    items, total = product_service.list_products(
        session, page=pagination.page, page_size=pagination.page_size
    )
    return ProductPage(
        items=items,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


@router.get(
    "/{product_id}",
    response_model=ProductRead,
    summary="Get a single product by id",
)
def get_product(product_id: int, session: SessionDep) -> ProductRead:
    return product_service.get_product_or_404(session, product_id=product_id)


@router.patch(
    "/{product_id}",
    response_model=ProductRead,
    summary="Partially update a product",
)
def update_product(
    product_id: int, payload: ProductUpdate, session: SessionDep
) -> ProductRead:
    return product_service.update_product(session, product_id=product_id, data=payload)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a product",
)
def delete_product(product_id: int, session: SessionDep) -> None:
    product_service.delete_product(session, product_id=product_id)
