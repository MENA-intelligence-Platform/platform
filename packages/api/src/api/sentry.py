"""Sentry SDK initialisation for the API process."""

from __future__ import annotations

import os


def init_sentry() -> None:
    dsn = os.getenv(
        "SENTRY_DSN",
        "https://1c648f7c76c40f95c66c95c94308fd54@o4507759307718656.ingest.de.sentry.io/4511310585921616",
    )
    if not dsn:
        return

    import sentry_sdk
    from sentry_sdk.integrations.fastapi import FastApiIntegration
    from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

    sentry_sdk.init(
        dsn=dsn,
        environment=os.getenv("ENVIRONMENT", "production"),
        release=os.getenv("RELEASE_VERSION", "unknown"),
        traces_sample_rate=float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1")),
        integrations=[
            FastApiIntegration(),
            SqlalchemyIntegration(),
        ],
        send_default_pii=False,
    )
