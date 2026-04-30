"""Stripe webhook handler — signature verification + event processing."""

from __future__ import annotations

import os
from typing import Any

import stripe
from fastapi import APIRouter, HTTPException, Request, status

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


async def _get_raw_body(request: Request) -> bytes:
    return await request.body()


@router.post("/stripe")
async def stripe_webhook(request: Request) -> dict[str, str]:
    """
    Verify Stripe webhook signature, then handle:
    - checkout.session.completed → create Order, record payment, send email
    - customer.subscription.updated / deleted → update Subscription status
    """
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    webhook_secret = os.environ.get("STRIPE_WEBHOOK_SECRET", "")

    if not webhook_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Webhook secret not configured",
        )

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except stripe.SignatureVerificationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid Stripe signature",
        ) from exc

    event_type: str = event["type"]
    data: dict[str, Any] = event["data"]["object"]

    if event_type == "checkout.session.completed":
        await _handle_checkout_completed(data)
    elif event_type in ("customer.subscription.updated", "customer.subscription.deleted"):
        await _handle_subscription_change(data, event_type)

    return {"status": "ok"}


async def _handle_checkout_completed(session: dict[str, Any]) -> None:
    """Mark order complete, provision download, send confirmation email."""
    # TODO: update Order.status = 'completed', send Resend email
    pass


async def _handle_subscription_change(subscription: dict[str, Any], event_type: str) -> None:
    """Sync subscription status to DB."""
    # TODO: update Subscription record
    pass
