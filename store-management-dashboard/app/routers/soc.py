"""SOC tools API - audit logs, security alerts, dashboard stats."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import AuditLog, SecurityAlert, Product, Sale
from app.schemas import AuditLogResponse, SecurityAlertResponse, DashboardStats
from app.soc import get_audit_logs, get_security_alerts, create_alert

router = APIRouter(prefix="/api/soc", tags=["soc"])


@router.get("/audit", response_model=list[AuditLogResponse])
async def audit_logs(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(100, le=500),
    resource: str | None = None,
):
    return await get_audit_logs(db, limit=limit, resource=resource)


@router.get("/alerts", response_model=list[SecurityAlertResponse])
async def security_alerts(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(50, le=200),
    status: str | None = None,
):
    return await get_security_alerts(db, limit=limit, status=status)


@router.post("/alerts")
async def trigger_alert(
    alert_type: str,
    title: str,
    description: str | None = None,
    severity: str = "medium",
    db: AsyncSession = Depends(get_db),
):
    """Create a security alert (e.g. from rule or external SOC tool)."""
    alert = await create_alert(db, alert_type, title, description, severity, source="api")
    return {"id": alert.id, "status": "created"}


@router.get("/dashboard", response_model=DashboardStats)
async def soc_dashboard(db: AsyncSession = Depends(get_db)):
    """Aggregated stats for main dashboard (store + SOC)."""
    products = await db.execute(select(func.count(Product.id)))
    total_products = products.scalar() or 0
    sales_q = await db.execute(select(func.count(Sale.id), func.coalesce(func.sum(Sale.total), 0)).select_from(Sale))
    row = sales_q.one()
    total_sales_count = row[0] or 0
    total_revenue = float(row[1] or 0)
    alerts_q = await db.execute(select(func.count(SecurityAlert.id)).where(SecurityAlert.status == "open"))
    alerts_open = alerts_q.scalar() or 0
    audit_q = await db.execute(select(func.count(AuditLog.id)))
    recent_audit_count = audit_q.scalar() or 0
    return DashboardStats(
        total_products=total_products,
        total_sales_count=total_sales_count,
        total_revenue=round(total_revenue, 2),
        alerts_open=alerts_open,
        recent_audit_count=recent_audit_count,
    )
