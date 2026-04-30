"""Supabase JWT verification middleware."""

from __future__ import annotations

import os
from typing import Optional

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

_bearer = HTTPBearer(auto_error=False)

_SUPABASE_JWKS_CACHE: dict | None = None


def _decode_jwt(token: str, supabase_url: str, anon_key: str) -> dict:
    """Decode and verify a Supabase JWT. Uses python-jose."""
    from jose import JWTError, jwt

    try:
        payload = jwt.decode(
            token,
            anon_key,
            algorithms=["HS256"],
            options={"verify_aud": False},
        )
        return payload
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        ) from exc


class CurrentUser:
    """Resolved user claims from JWT."""

    def __init__(self, user_id: str, email: str, is_admin: bool) -> None:
        self.user_id = user_id
        self.email = email
        self.is_admin = is_admin


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
) -> CurrentUser:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    supabase_url = os.environ.get("SUPABASE_URL", "")
    anon_key = os.environ.get("SUPABASE_ANON_KEY", "")

    payload = _decode_jwt(credentials.credentials, supabase_url, anon_key)

    user_id: str = payload.get("sub", "")
    email: str = payload.get("email", "")
    app_meta: dict = payload.get("app_metadata", {})
    is_admin: bool = bool(app_meta.get("is_admin", False))

    return CurrentUser(user_id=user_id, email=email, is_admin=is_admin)


def require_admin(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin required")
    return user
