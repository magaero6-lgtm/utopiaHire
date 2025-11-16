from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel


class ErrorDetail(BaseModel):
    """Error detail information"""
    code: str
    message: str
    field: Optional[str] = None


class ApiResponse(BaseModel):
    """Standard API response wrapper"""
    success: bool
    data: Optional[Any] = None
    error: Optional[ErrorDetail] = None
    message: Optional[str] = None


class PaginationMeta(BaseModel):
    """Pagination metadata"""
    total: int
    page: int
    page_size: int
    total_pages: int


class PaginatedResponse(BaseModel):
    """Paginated API response"""
    success: bool
    data: list[Any]
    pagination: PaginationMeta
    message: Optional[str] = None
