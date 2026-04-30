# Changelog

All notable changes to this project will be documented in this file.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-04-30
### Added
- `packages/api/src/api/sentry.py` — Sentry SDK init (FastAPI + SQLAlchemy + arq integrations, PII-stripped)
- `packages/web/src/lib/sentry.ts` — optional Sentry init for web (dynamic require, no build-time dep)
- `packages/web/sentry.client.config.ts` + `sentry.server.config.ts`
- Plausible Analytics script tag in layout.tsx (cookieless, controlled by `NEXT_PUBLIC_PLAUSIBLE_DOMAIN`)
- `infra/scripts/backup_postgres.sh` — daily Postgres → R2 backup with 30-day retention + pruning
- `infra/scripts/restore_postgres.sh` — restore from named R2 backup with 5-second abort window
- `infra/load-tests/smoke.js` — k6 smoke test (3 VUs × 30s, p95 < 500ms gate)
- `infra/load-tests/load.js` — k6 full load test (ramp to 100 VUs, p95 catalog < 2000ms, preview < 5000ms, error rate < 1%)
- `packages/web/src/app/terms/page.tsx` — Terms of Service (license, refunds, IP, governing law)
- `packages/web/src/app/privacy/page.tsx` — Privacy Policy (data collected, processors, GDPR rights)
- `packages/web/src/app/methodology/page.tsx` — Methodology (data sources, indicator computation, disclosure control, reproducibility)
- `LAUNCH.md` — production launch checklist (must-do + should-do + day-of + rollback)
- `CONTRIBUTING.md` — final pass with adapter guide and PR checklist
- `README.md` — final pass: badges, report table, quickstart, stack table, architecture diagram
- `sales/templates/hn_post.md` — Show HN launch post template
- `sentry-sdk[fastapi]>=2.0` added to packages/api dependencies

### Changed
- `packages/api/src/api/main.py` — calls `init_sentry()` on startup
- All quality gates: 18 web tests ✓, 25 CLI tests ✓, tsc clean ✓

## [0.6.0] - 2026-04-30
### Added
- `packages/cli` — full operator CLI package (`mi` command)
  - `mi data ingest <country> <dataset>` — adapter dispatch, parquet output, optional DB upsert
  - `mi data list` — renders data registry table
  - `mi report generate <template> <country> <year> [--sample]` — calls report-generator
  - `mi report publish <pdf> --slug` — uploads to R2, returns signed URL
  - `mi sales send --csv --sequence --step --dry-run` — personalizes + previews outbound sequence emails
  - `mi sales sample --to --report [--dry-run]` — dispatches watermarked sample PDF via Resend
- `sales/templates/` — 6 email templates: direct, pain_point, peer_credibility, purchase_confirmation, sample_delivery, subscription_welcome
- `sales/sequences.yaml` — 3 outbound sequences (default, pe_focused, consultant_focused), 3-touch cadence, reply handling config
- `sales/leads.csv.example` — 20 representative MENA-focused lead rows
- `packages/api/src/api/email.py` — Resend transactional email module: purchase_confirmation, sample_delivery, subscription_welcome
- `packages/api/src/api/routers/webhooks.py` — wired email dispatch into checkout.session.completed and customer.subscription.created events
- 25 CLI tests passing, 60.24% coverage

## [0.5.0] - 2026-04-29
### Added
- `packages/web` — Next.js 14 App Router frontend (complete Phase 4)
- Design system: Button (default/gold/outline/ghost/link + 5 sizes), Card family, Badge (5 variants), Input, Separator
- Brand components: PriceTag, ReportCard (with flag, sector, price), SamplePreview (iframe with gradient lock overlay)
- NavBar (sticky, transparent), Footer (email capture, nav columns)
- Landing page `/` — hero (navy), problem statement, 3 featured report cards, what's-inside preview, pricing tiers ($799/$2,400/$5k+), trust band, FAQ accordion, CTA banner
- Reports catalog `/reports` — server-rendered with country/sector filter chips, empty state
- Report detail `/reports/[slug]` — structured data (schema.org Product), Stripe checkout form, sample preview embed, sidebar purchase card
- Auth: `/login` magic-link form via Supabase OTP
- Customer dashboard `/dashboard` — empty state + purchased report download card design
- Admin panel `/admin` — metrics placeholder, role-gated
- Insights blog `/insights` — coming-soon placeholder
- API routes: `POST /api/checkout` (Stripe Checkout Session), `GET /api/reports/[slug]/preview` (proxy), `POST /api/leads` (proxy to FastAPI), `POST /api/auth/magic-link` (Supabase OTP)
- SEO: `sitemap.ts` (all report URLs), `robots.ts` (blocks /admin, /dashboard, /api/)
- `src/lib/catalog.ts` — 6-report static catalog with filterReports(), getReport()
- Fonts via `next/font/google` — Inter + Source_Serif_4 with CSS variable injection
- 18 vitest tests passing, TypeScript strict mode clean
- Report catalog: TN consumer-spending-2022, TN labor-market-2023, TN digital-financial-inclusion-2023, MA consumer-spending-2022, EG labor-market-2023, JO financial-inclusion-2022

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
