"""AWS integration - S3 (reports/assets), CloudWatch (logs & metrics for SOC)."""
import json
from datetime import datetime
from typing import Any

from app.config import get_settings

settings = get_settings()
_s3 = None
_logs = None
_cloudwatch = None


def _get_s3():
    global _s3
    if _s3 is None and (settings.aws_access_key_id or not settings.aws_region):
        try:
            import boto3
            _s3 = boto3.client(
                "s3",
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id or "",
                aws_secret_access_key=settings.aws_secret_access_key or "",
            )
            if not settings.aws_access_key_id:
                _s3 = boto3.client("s3", region_name=settings.aws_region)
        except Exception:
            _s3 = False  # disabled
    return _s3 if _s3 else None


def _get_logs():
    global _logs
    if _logs is None:
        try:
            import boto3
            _logs = boto3.client(
                "logs",
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id or "",
                aws_secret_access_key=settings.aws_secret_access_key or "",
            )
            if not settings.aws_access_key_id:
                _logs = boto3.client("logs", region_name=settings.aws_region)
        except Exception:
            _logs = False
    return _logs if _logs else None


def _get_cloudwatch():
    global _cloudwatch
    if _cloudwatch is None:
        try:
            import boto3
            _cloudwatch = boto3.client(
                "cloudwatch",
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id or "",
                aws_secret_access_key=settings.aws_secret_access_key or "",
            )
            if not settings.aws_access_key_id:
                _cloudwatch = boto3.client("cloudwatch", region_name=settings.aws_region)
        except Exception:
            _cloudwatch = False
    return _cloudwatch if _cloudwatch else None


async def s3_upload(key: str, body: bytes | str, content_type: str = "application/octet-stream") -> bool:
    """Upload file/report to S3."""
    client = _get_s3()
    bucket = settings.s3_bucket
    if not client or not bucket:
        return False
    try:
        if isinstance(body, str):
            body = body.encode("utf-8")
        client.put_object(Bucket=bucket, Key=key, Body=body, ContentType=content_type)
        return True
    except Exception:
        return False


async def cloudwatch_log(message: str, log_stream: str = "application", extra: dict[str, Any] | None = None):
    """Send log to AWS CloudWatch Logs (SOC visibility)."""
    if not settings.audit_log_to_cloudwatch or not settings.cloudwatch_log_group:
        return
    client = _get_logs()
    if not client:
        return
    try:
        log_stream_name = log_stream or "application"
        payload = {"message": message, "timestamp": datetime.utcnow().isoformat()}
        if extra:
            payload.update(extra)
        client.put_log_events(
            logGroupName=settings.cloudwatch_log_group,
            logStreamName=log_stream_name,
            logEvents=[{"timestamp": int(datetime.utcnow().timestamp() * 1000), "message": json.dumps(payload)}],
        )
    except Exception:
        pass


async def cloudwatch_metric(name: str, value: float, unit: str = "Count", dimensions: list | None = None):
    """Put custom metric to CloudWatch (for SOC dashboards)."""
    client = _get_cloudwatch()
    if not client:
        return
    try:
        client.put_metric_data(
            Namespace="StoreDashboard",
            MetricData=[
                {
                    "MetricName": name,
                    "Value": value,
                    "Unit": unit,
                    "Timestamp": datetime.utcnow(),
                    "Dimensions": dimensions or [],
                }
            ],
        )
    except Exception:
        pass
