"""Pydantic schemas for API."""
from datetime import datetime
from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str
    sku: str
    price: float
    quantity: int = 0
    category: str | None = None


class ProductResponse(BaseModel):
    id: int
    name: str
    sku: str
    price: float
    quantity: int
    category: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class SaleCreate(BaseModel):
    product_id: int
    quantity: int


class SaleResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    total: float
    sold_at: datetime

    class Config:
        from_attributes = True


class AuditLogResponse(BaseModel):
    id: int
    user_id: int | None
    action: str
    resource: str
    resource_id: str | None
    details: str | None
    severity: str
    created_at: datetime

    class Config:
        from_attributes = True


class SecurityAlertResponse(BaseModel):
    id: int
    alert_type: str
    title: str
    description: str | None
    severity: str
    status: str
    source: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_products: int
    total_sales_count: int
    total_revenue: float
    alerts_open: int
    recent_audit_count: int
