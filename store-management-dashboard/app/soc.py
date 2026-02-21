"""SOC tools: audit logging, security alerts, integration with AWS CloudWatch."""
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditLog, SecurityAlert
from app.aws_client import cloudwatch_log, cloudwatch_metric
from app.config import get_settings

settings = get_settings()


async def log_audit(
    db: AsyncSession,
    action: str,
    resource: str,
    user_id: int | None = None,
    resource_id: str | None = None,
    details: str | None = None,
    ip_address: str | None = None,
    severity: str = "info",
):
    """Record audit event in SQL and optionally send to CloudWatch (SOC)."""
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource=resource,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address,
        severity=severity,
    )
    db.add(entry)
    await db.flush()
    if settings.audit_log_to_cloudwatch:
        await cloudwatch_log(
            f"Audit: {action} on {resource}",
            log_stream="audit",
            extra={"action": action, "resource": resource, "resource_id": resource_id, "severity": severity},
        )
    return entry


async def create_alert(
    db: AsyncSession,
    alert_type: str,
    title: str,
    description: str | None = None,
    severity: str = "medium",
    source: str = "api",
):
    """Create security alert (SOC)."""
    alert = SecurityAlert(
        alert_type=alert_type,
        title=title,
        description=description,
        severity=severity,
        source=source,
    )
    db.add(alert)
    await db.flush()
    if settings.enable_soc_alerts:
        await cloudwatch_metric("SecurityAlerts", 1, "Count", [{"Name": "Type", "Value": alert_type}])
    return alert


async def get_audit_logs(db: AsyncSession, limit: int = 100, resource: str | None = None):
    """Query audit logs for SOC dashboard."""
    q = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
    if resource:
        q = q.where(AuditLog.resource == resource)
    result = await db.execute(q)
    return result.scalars().all()


async def get_security_alerts(db: AsyncSession, limit: int = 50, status: str | None = None):
    """Query security alerts for SOC dashboard."""
    q = select(SecurityAlert).order_by(SecurityAlert.created_at.desc()).limit(limit)
    if status:
        q = q.where(SecurityAlert.status == status)
    result = await db.execute(q)
    return result.scalars().all()
