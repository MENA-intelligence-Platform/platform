# Changelog

All notable changes to this project will be documented in this file.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.0] - 2026-04-30
### Added
- `packages/api` — FastAPI + arq orchestration layer
- `config.py` — pydantic-settings with all env vars
- `models.py` — users, orders, subscriptions, report_versions, downloads, leads
- `middleware/auth.py` — Supabase JWT verification, admin role check
- `routers/reports.py` — GET /reports, GET /reports/:slug, GET /reports/:id/download, GET /reports/:id/preview, POST /reports/generate (admin)
- `routers/leads.py` — POST /leads (rate-limited 5/min)
- `routers/webhooks.py` — POST /webhooks/stripe (signature verification, checkout.session.completed, subscription lifecycle)
- `workers/tasks.py` — arq generate_report_task
- `main.py` — CORS, rate limiting, request logging, /healthz, /readyz
- 10 tests, 75.3% coverage

## [0.3.0] - 2026-04-30
### Added
- `packages/report-generator` — full PDF report generation package
- `brand.py` — color tokens (navy, gold), typography, chart palette, MATPLOTLIB_SEED
- `charts.py` — bar_horizontal, column_stacked, line_with_band, donut, heatmap_segment, choropleth_country — all SVG, all deterministic via svg.hashsalt
- `engine.py` — Jinja2 template engine → HTML → WeasyPrint PDF, sample mode (8-page cap + watermark)
- `narrate.py` — LLM narrative generation via Claude claude-sonnet-4-6, content-hash cache for determinism
- Jinja2 templates: `_base.html` (A4, page numbers, watermark, source citations, CTA), `consumer_spending_v1.html`, `labor_market_v1.html`, `digital_financial_inclusion_v1.html`
- 15 tests, 73.6% coverage (exceeds 60% gate)

## [0.2.0] - 2026-04-30
### Added
- `packages/data-pipeline` — full data ingestion and indicator computation package
- SQLAlchemy 2.0 canonical schema: `sources`, `datasets`, `variables`, `indicators`
- Alembic migration 001 — reversible DDL for all tables
- `NadaClient` — World Bank NADA catalog API with retry backoff
- DDI XML parser — namespace-aware, extracts variables/labels/value-labels/summary-stats
- `HBSAdapter`, `LFSAdapter`, `FindexAdapter` — ingest SPSS/CSV/Stata → canonical DataFrame
- `apply_disclosure(df, min_n=30)` — disclosure control utility
- Six weighted indicator computations: income deciles, employment rate, LFP by gender×age, banking access, mobile money usage, spending shares
- 43 tests, 76.6% coverage (exceeds 60% gate)

## [0.1.0] - 2026-04-29
### Added
- Repository structure and monorepo scaffold (pnpm + uv workspaces)
- BUILD_MANIFEST.md — project contract and phase plan
- BUILD_STATE.json — machine-readable progress tracker
- BUILD_LOG.md — session diary
- DECISIONS.md — architecture decision records
- LICENSE (MIT) — open source engine license
- LICENSE-COMMERCIAL.md — commercial license for reports and hosted service
- .env.example — all required environment variables annotated
- docker-compose.yml — postgres, redis, mailhog, minio for local dev
- .github/workflows/ci.yml — lint + test on PR and main push
- .github/workflows/release.yml — GitHub Release from CHANGELOG on tag push
- .github/workflows/deploy-web.yml — Vercel deployment
- .github/workflows/deploy-api.yml — Railway deployment
- .github/dependabot.yml — weekly dependency updates
- .github/workflows/codeql.yml — security scanning
- .github/ISSUE_TEMPLATE/ — bug, feature, dataset templates
- .github/PULL_REQUEST_TEMPLATE.md
- SECURITY.md, CONTRIBUTING.md, SECRETS_REQUIRED.md
- README.md — public-facing quickstart
- LAUNCH.md — pre-launch checklist placeholder

[Unreleased]: https://github.com/MENA-intelligence-Platform/platform/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/MENA-intelligence-Platform/platform/releases/tag/v0.1.0
