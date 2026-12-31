"""Reusable FastAPI dependencies shared across API versions/endpoints."""
from typing import Annotated

from fastapi import Depends, Query
from sqlmodel import Session

from app.core.config import settings
from app.core.database import get_session

SessionDep = Annotated[Session, Depends(get_session)]


class Pagination:
    """Common `?page=&page_size=` query params, validated in one place."""

    def __init__(
        self,
        page: Annotated[int, Query(ge=1, description="1-indexed page number")] = 1,
        page_size: Annotated[
            int, Query(ge=1, le=settings.MAX_PAGE_SIZE, description="Items per page")
        ] = settings.DEFAULT_PAGE_SIZE,
    ) -> None:
        self.page = page
        self.page_size = page_size


PaginationDep = Annotated[Pagination, Depends()]
