"""
Generic CRUD base class.

Concrete resources (Product, and any future model) subclass `CRUDBase` to get
create/read/update/delete/list operations for free, only writing the parts
that are genuinely resource-specific. This avoids copy-pasted database code
as the number of resources grows.
"""
from typing import Any, Generic, TypeVar

from sqlmodel import Session, SQLModel, func, select

ModelType = TypeVar("ModelType", bound=SQLModel)
CreateSchemaType = TypeVar("CreateSchemaType", bound=SQLModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=SQLModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: type[ModelType]) -> None:
        self.model = model

    def get(self, session: Session, id: int) -> ModelType | None:
        return session.get(self.model, id)

    def list(
        self, session: Session, *, offset: int = 0, limit: int = 20
    ) -> tuple[list[ModelType], int]:
        items = session.exec(select(self.model).offset(offset).limit(limit)).all()
        total = session.exec(select(func.count()).select_from(self.model)).one()
        return list(items), total

    def create(self, session: Session, *, obj_in: CreateSchemaType) -> ModelType:
        db_obj = self.model.model_validate(obj_in)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj

    def update(
        self, session: Session, *, db_obj: ModelType, obj_in: UpdateSchemaType
    ) -> ModelType:
        update_data: dict[str, Any] = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj

    def delete(self, session: Session, *, db_obj: ModelType) -> None:
        session.delete(db_obj)
        session.commit()
