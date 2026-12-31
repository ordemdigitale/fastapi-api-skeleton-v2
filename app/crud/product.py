"""Product-specific CRUD, extending the generic CRUDBase."""
from sqlmodel import Session, select

from app.crud.base import CRUDBase
from app.models.product import Product, ProductCreate, ProductUpdate


class CRUDProduct(CRUDBase[Product, ProductCreate, ProductUpdate]):
    def get_by_sku(self, session: Session, *, sku: str) -> Product | None:
        return session.exec(select(Product).where(Product.sku == sku)).first()


product = CRUDProduct(Product)
