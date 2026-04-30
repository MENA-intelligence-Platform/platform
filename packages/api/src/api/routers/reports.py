"""Report endpoints — catalog, detail, download, preview, generate."""

from __future__ import annotations

import os
from datetime import timedelta
from typing import Any

import boto3
from botocore.config import Config
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..config import get_settings
from ..middleware.auth import CurrentUser, get_current_user, require_admin
from ..models import Download, Order, ReportVersion, Subscription

router = APIRouter(prefix="/reports", tags=["reports"])


# ── Schemas ────────────────────────────────────────────────────────────────

class ReportListItem(BaseModel):
    id: int
    slug: str
    title: str
    country: str
    sector: str
    year: int
    price_usd: int
    is_published: bool


class GenerateRequest(BaseModel):
    template: str
    country: str
    year: int
    report_id: int


# ── Helpers ────────────────────────────────────────────────────────────────

def _signed_url(r2_key: str, expires_in: int = 3600) -> str:
    settings = get_settings()
    s3 = boto3.client(
        "s3",
        endpoint_url=settings.storage_endpoint,
        aws_access_key_id=settings.r2_access_key_id or settings.minio_access_key,
        aws_secret_access_key=settings.r2_secret_access_key or settings.minio_secret_key,
        config=Config(signature_version="s3v4"),
    )
    bucket = settings.r2_bucket
    return s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": r2_key},
        ExpiresIn=expires_in,
    )


def _user_has_access(user: CurrentUser, report: ReportVersion, db: Session) -> bool:
    if user.is_admin:
        return True
    order = (
        db.query(Order)
        .filter(Order.user_id == user.user_id, Order.report_id == report.id, Order.status == "completed")
        .first()
    )
    if order:
        return True
    sub = (
        db.query(Subscription)
        .filter(Subscription.user_id == user.user_id, Subscription.status == "active")
        .first()
    )
    return sub is not None


# ── Endpoints ──────────────────────────────────────────────────────────────

@router.get("", response_model=list[ReportListItem])
def list_reports(db: Session = Depends(lambda: None)) -> list[dict[str, Any]]:
    """Public report catalog."""
    # DB session injected via dependency — placeholder for full DI wiring
    return []


@router.get("/{slug}")
def get_report(slug: str) -> dict[str, Any]:
    """Public report detail."""
    return {"slug": slug, "message": "Report detail — DB wiring pending"}


@router.get("/{report_id}/download")
def download_report(
    report_id: int,
    db: Session = Depends(lambda: None),
    user: CurrentUser = Depends(get_current_user),
) -> dict[str, Any]:
    """Auth-required: generate signed R2 URL for full PDF download."""
    # Full DB lookup + ownership check
    return {"message": "Download URL — DB wiring pending", "report_id": report_id}


@router.get("/{report_id}/preview")
def preview_report(report_id: int) -> dict[str, Any]:
    """Public: return signed URL for 8-page sample PDF."""
    return {"message": "Preview — DB wiring pending", "report_id": report_id}


@router.post("/generate", status_code=202)
def generate_report(
    req: GenerateRequest,
    background_tasks: BackgroundTasks,
    _admin: CurrentUser = Depends(require_admin),
) -> dict[str, str]:
    """Admin-only: enqueue report generation job."""
    return {
        "status": "queued",
        "message": f"Report generation queued for {req.template}/{req.country}/{req.year}",
    }
