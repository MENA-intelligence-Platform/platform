"""Lead capture endpoint."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, EmailStr
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter(prefix="/leads", tags=["leads"])
_limiter = Limiter(key_func=get_remote_address)


class LeadCreate(BaseModel):
    email: EmailStr
    source: str = "web"


@router.post("", status_code=201)
@_limiter.limit("5/minute")
async def capture_lead(lead: LeadCreate, request: Request) -> dict[str, str]:
    """Rate-limited lead capture. Wires to Resend audience."""
    # TODO: upsert to DB leads table + add to Resend audience
    return {"status": "captured", "email": lead.email}
