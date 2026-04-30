"""Tests for health endpoints and app startup."""

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_healthz():
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_readyz():
    resp = client.get("/readyz")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "version" in data


def test_openapi_schema_accessible():
    resp = client.get("/api/v1/openapi.json")
    assert resp.status_code == 200
    schema = resp.json()
    assert "paths" in schema


def test_reports_catalog_returns_200():
    resp = client.get("/api/v1/reports")
    assert resp.status_code == 200


def test_reports_detail_returns_200():
    resp = client.get("/api/v1/reports/some-slug")
    assert resp.status_code == 200


def test_generate_requires_auth():
    resp = client.post(
        "/api/v1/reports/generate",
        json={"template": "consumer_spending_v1", "country": "tn", "year": 2024, "report_id": 1},
    )
    assert resp.status_code == 401


def test_lead_capture_valid_email():
    resp = client.post("/api/v1/leads", json={"email": "test@example.com", "source": "test"})
    assert resp.status_code == 201
    assert resp.json()["email"] == "test@example.com"


def test_lead_capture_invalid_email():
    resp = client.post("/api/v1/leads", json={"email": "not-an-email"})
    assert resp.status_code == 422


def test_stripe_webhook_missing_secret_returns_500():
    import os
    os.environ.pop("STRIPE_WEBHOOK_SECRET", None)
    resp = client.post(
        "/api/v1/webhooks/stripe",
        content=b"{}",
        headers={"stripe-signature": "t=123,v1=abc"},
    )
    assert resp.status_code == 500


def test_stripe_webhook_bad_signature_returns_400():
    import os
    os.environ["STRIPE_WEBHOOK_SECRET"] = "whsec_test"
    resp = client.post(
        "/api/v1/webhooks/stripe",
        content=b'{"type":"test"}',
        headers={"stripe-signature": "t=123,v1=badsig"},
    )
    assert resp.status_code == 400
    os.environ.pop("STRIPE_WEBHOOK_SECRET", None)
