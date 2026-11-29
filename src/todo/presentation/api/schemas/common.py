from pydantic import BaseModel, Field

from todo.application.common.pagination import Pagination, PaginationResult, SortOrder


class ErrorResponse(BaseModel):
    code: str
    detail: str


class PaginationParams(BaseModel):
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=100)
    order: SortOrder = SortOrder.ASC

    def to_pagination(self) -> Pagination:
        return Pagination(offset=self.offset, limit=self.limit, order=self.order)


class PaginationResponse(BaseModel):
    offset: int | None
    limit: int | None
    total: int
    order: SortOrder

    @classmethod
    def from_result(cls, result: PaginationResult) -> PaginationResponse:
        return cls(offset=result.offset, limit=result.limit, total=result.total, order=result.order)
