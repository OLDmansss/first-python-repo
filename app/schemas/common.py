from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field


T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    code: int = 0
    message: str = "success"
    data: T


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)


class SortParams(BaseModel):
    sort_by: str | None = Field(default=None, description="Model field to sort by")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")


class PageMeta(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int


class PageData(BaseModel, Generic[T]):
    items: list[T]
    meta: PageMeta


class MessageOut(BaseModel):
    message: str = "ok"


def build_page_meta(total: int, page: int, page_size: int) -> PageMeta:
    pages = total // page_size
    if total % page_size:
        pages += 1
    return PageMeta(total=total, page=page, page_size=page_size, total_pages=max(1, pages))
