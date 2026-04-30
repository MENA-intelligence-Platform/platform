"""Tests for email renderer."""

import pytest
from pathlib import Path
from mi.email_renderer import render_email


CONTEXT = {
    "firstName": "Sara",
    "company": "Abraaj Group",
    "country": "Tunisia",
    "sector": "Private Equity",
    "sectorKeyword": "portfolio exposure",
    "senderName": "The Maghreb Insights Team",
    "reportSlug": "tunisia-consumer-spending-2022",
}


def test_render_direct():
    result = render_email("direct", CONTEXT)
    assert "Subject" not in result["subject"]  # subject is rendered, not frontmatter key
    assert "Sara" in result["body"]
    assert "Tunisia" in result["body"]
    assert result["subject"]
    assert result["preview_text"]


def test_render_pain_point():
    result = render_email("pain_point", CONTEXT)
    assert "Abraaj Group" in result["body"]
    assert "$799" in result["body"]


def test_render_peer_credibility():
    ctx = {
        **CONTEXT,
        "peerCompany": "a PE firm",
        "peerIndustry": "investment",
        "reportTitle": "Tunisia Consumer Spending 2022",
        "benefitOne": "Governorate breakdowns",
        "benefitTwo": "Income decile analysis",
        "benefitThree": "Digital readiness data",
    }
    result = render_email("peer_credibility", ctx)
    assert result["body"]
    assert "Tunisia Consumer Spending 2022" in result["body"]


def test_render_purchase_confirmation():
    ctx = {
        "firstName": "Sara",
        "reportTitle": "Tunisia Consumer Spending 2022",
        "reportPages": "68",
        "downloadUrl": "https://example.com/download/abc123",
        "orderId": "ORD-001",
        "purchaseDate": "2026-04-29",
        "amount": "799",
        "dashboardUrl": "https://maghrebinsights.co/dashboard",
        "senderName": "The Maghreb Insights Team",
    }
    result = render_email("purchase_confirmation", ctx)
    assert "ORD-001" in result["body"]
    assert "https://example.com/download/abc123" in result["body"]


def test_render_sample_delivery():
    ctx = {
        "firstName": "Marc",
        "reportTitle": "Tunisia Consumer Spending 2022",
        "reportPages": "68",
        "reportUrl": "https://maghrebinsights.co/reports/tunisia-consumer-spending-2022",
        "reportHighlights": "- Governorate breakdowns\n- Income decile data",
        "sampleUrl": "https://example.com/sample.pdf",
        "senderName": "The Maghreb Insights Team",
    }
    result = render_email("sample_delivery", ctx)
    assert "SAMPLE10" in result["body"]
    assert "Marc" in result["body"]


def test_unknown_template_raises():
    with pytest.raises(FileNotFoundError):
        render_email("nonexistent_variant", {})
