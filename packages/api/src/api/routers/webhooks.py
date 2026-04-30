"""Stripe webhook handler — signature verification + event processing."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import stripe
import structlog
from fastapi import APIRouter, HTTPException, Request, status

log = structlog.get_logger()
router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/stripe")
async def stripe_webhook(request: Request) -> dict[str, str]:
    """
    Verify Stripe webhook signature, then handle:
    - checkout.session.completed → create Order, provision download, send email
    - customer.subscription.updated / deleted → sync Subscription status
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

    log.info("stripe_webhook.received", event_type=event_type, event_id=event.get("id"))

    if event_type == "checkout.session.completed":
        await _handle_checkout_completed(data)
    elif event_type in ("customer.subscription.updated", "customer.subscription.deleted"):
        await _handle_subscription_change(data, event_type)
    elif event_type == "customer.subscription.created":
        await _handle_subscription_created(data)

    return {"status": "ok"}


async def _handle_checkout_completed(session: dict[str, Any]) -> None:
    """Mark order complete, generate signed download URL, send confirmation email."""
    from api.email import send_purchase_confirmation

    slug: str = session.get("metadata", {}).get("slug", "")
    customer_email: str = session.get("customer_details", {}).get("email", "")
    customer_name: str = session.get("customer_details", {}).get("name", "") or ""
    order_id: str = session.get("id", "unknown")
    amount: int = session.get("amount_total", 0)

    log.info(
        "checkout.completed",
        slug=slug,
        email=customer_email,
        order_id=order_id,
        amount_cents=amount,
    )

    # Build a download URL — in production this would be a signed R2 URL
    base_url = os.getenv("NEXT_PUBLIC_BASE_URL", "https://maghrebinsights.co")
    download_url = f"{base_url}/api/reports/{slug}/download?order={order_id}"

    if customer_email:
        first_name = customer_name.split()[0] if customer_name else "there"
        send_purchase_confirmation(
            to_email=customer_email,
            first_name=first_name,
            report_title=_slug_to_title(slug),
            report_pages=68,  # would come from catalog DB in production
            download_url=download_url,
            order_id=order_id,
            purchase_date=datetime.now(tz=timezone.utc).strftime("%Y-%m-%d"),
            amount_cents=amount,
        )


async def _handle_subscription_created(subscription: dict[str, Any]) -> None:
    """Send welcome email when a new subscription is created."""
    from api.email import send_subscription_welcome

    customer_id: str = subscription.get("customer", "")
    subscription_id: str = subscription.get("id", "")

    # Resolve customer email via Stripe API
    customer_email = ""
    first_name = "there"
    try:
        customer = stripe.Customer.retrieve(customer_id)
        customer_email = customer.get("email", "")
        name = customer.get("name", "")
        first_name = name.split()[0] if name else "there"
    except Exception:  # noqa: BLE001
        log.warning("subscription_created.customer_lookup_failed", customer_id=customer_id)

    if not customer_email:
        return

    next_ts = subscription.get("current_period_end", 0)
    next_date = datetime.fromtimestamp(next_ts, tz=timezone.utc).strftime("%B %d, %Y") if next_ts else "—"
    start_ts = subscription.get("current_period_start", 0)
    start_date = datetime.fromtimestamp(start_ts, tz=timezone.utc).strftime("%B %d, %Y") if start_ts else "—"

    base_url = os.getenv("NEXT_PUBLIC_BASE_URL", "https://maghrebinsights.co")
    billing_portal = f"{base_url}/dashboard"

    send_subscription_welcome(
        to_email=customer_email,
        first_name=first_name,
        subscription_id=subscription_id,
        start_date=start_date,
        next_billing_date=next_date,
        billing_portal_url=billing_portal,
    )


async def _handle_subscription_change(subscription: dict[str, Any], event_type: str) -> None:
    """Log subscription status changes — DB sync would go here."""
    log.info(
        "subscription.changed",
        event_type=event_type,
        subscription_id=subscription.get("id"),
        status=subscription.get("status"),
    )


def _slug_to_title(slug: str) -> str:
    """Best-effort slug → human-readable title."""
    mapping = {
        "tunisia-consumer-spending-2022": "Tunisia Consumer Spending & Household Budget Survey 2022",
        "tunisia-labor-market-2023": "Tunisia Labor Market & Employment Outlook 2023",
        "tunisia-digital-financial-inclusion-2023": "Tunisia Digital & Financial Inclusion Index 2023",
        "morocco-consumer-spending-2022": "Morocco Household Consumption Survey 2022",
        "egypt-labor-market-2023": "Egypt Labor Force Survey — Quarterly Trends 2023",
        "jordan-financial-inclusion-2022": "Jordan Financial Inclusion & Digital Payments 2022",
    }
    return mapping.get(slug, slug.replace("-", " ").title())
