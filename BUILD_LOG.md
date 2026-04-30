# Build Log — Maghreb Insights Platform

## Session 2026-04-30 18:00 (Phase 6 Production Hardening → v1.0.0)
- Sentry: packages/api/sentry.py (FastAPI+SQLAlchemy+arq integrations), packages/web/src/lib/sentry.ts (dynamic require, no build dep), sentry.client/server.config.ts
- Plausible Analytics: conditional script tag in layout.tsx via NEXT_PUBLIC_PLAUSIBLE_DOMAIN
- Postgres backup: infra/scripts/backup_postgres.sh (daily → R2, 30-day retention, pruning), restore_postgres.sh
- k6 load tests: smoke.js (3 VUs, p95 < 500ms), load.js (ramp to 100 VUs, p95 catalog < 2s, preview < 5s, error rate < 1%)
- Legal pages: /terms (ToS), /privacy (Privacy Policy, GDPR), /methodology (data sources, disclosure control, reproducibility)
- LAUNCH.md: full pre-launch checklist (infra, payments, email, auth, SEO, monitoring, legal, security, rollback plan)
- CONTRIBUTING.md: final pass with adapter guide, PR checklist
- README.md: final pass — badges, report catalog table, quickstart commands, full stack table, architecture layout
- sales/templates/hn_post.md: Show HN launch post
- Fixed: @sentry/nextjs type resolution (dynamic require pattern, no static import)
- All quality gates: 18 web tests ✓, 25 CLI tests ✓, tsc clean ✓
- BUILD_STATE.json → v1.0.0 (phase: shipped), CHANGELOG.md updated
- Remaining manual actions: LAUNCH.md checklist (secrets, domain, Stripe live mode, Resend DNS, Sentry DSN, Plausible domain)

## Session 2026-04-30 11:00 (Phase 5 Sales Infrastructure)
- Resumed Phase 5 from prior session (sequences.yaml half-built)
- Created all 6 email templates in sales/templates/: direct, pain_point, peer_credibility, purchase_confirmation, sample_delivery, subscription_welcome
- Built sales/sequences.yaml — 3 sequences (default, pe_focused, consultant_focused), 3-touch cadence D0/D4/D10
- Created sales/leads.csv.example with 20 representative leads
- Scaffolded packages/cli — full mi CLI with data, report, and sales command groups
- mi sales send: renders personalized sequence emails from CSV, dry-run default
- mi sales sample: dispatches watermarked sample PDF via Resend
- mi report generate/publish: calls report-generator + R2 upload
- mi data ingest/list: adapter dispatch + registry display
- Wired Resend into packages/api email.py module
- Updated webhooks.py: checkout.session.completed → send_purchase_confirmation, customer.subscription.created → send_subscription_welcome
- Fixed: hatchling wheel packages path, deprecated tool.uv.dev-dependencies → dependency-groups
- 25 CLI tests passing, 60.24% coverage (gate: 60%)
- BUILD_STATE.json → v0.6.0, CHANGELOG.md updated
- Next: Phase 6 production hardening

## Session 2026-04-29 10:00 (Phase 4 Web, continued)
- Resumed Phase 4 from prior session (button.tsx + card.tsx complete, pnpm install pending)
- Created UI components: badge.tsx, input.tsx, separator.tsx
- Created brand components: PriceTag, ReportCard, SamplePreview, NavBar, Footer
- Built `src/lib/catalog.ts` — 6-report static catalog
- Built all pages: / (landing), /reports (catalog), /reports/[slug] (detail), /login, /dashboard, /admin, /insights
- Built API routes: /api/checkout (Stripe), /api/leads (proxy), /api/auth/magic-link (Supabase), /api/reports/[slug]/preview (proxy)
- Added sitemap.ts and robots.ts
- Migrated fonts from Google Fonts import to next/font/google CSS variables
- Ran `pnpm install` — all dependencies installed
- 18 vitest tests passing, tsc --noEmit clean
- BUILD_STATE.json → v0.5.0, CHANGELOG.md updated
- Next: Phase 5 (email templates, sales sequences)

## Session 2026-04-29 23:00
- Started at: Phase 0, Task 0.1 (init git repo)
- Completed:
  - task_0.1: Git repo initialized locally (F:/mena project), commit 45d3ed9
  - task_0.2: BUILD_STATE.json, BUILD_LOG.md, DECISIONS.md, CHANGELOG.md created
  - task_0.3: LICENSE (MIT) + LICENSE-COMMERCIAL.md written
  - task_0.4: pnpm-workspace.yaml + pyproject.toml (uv workspace) set up
  - task_0.5: .env.example with all 35+ annotated variables
  - task_0.6: docker-compose.yml — postgres:16, redis:7, mailhog, minio + minio-init
  - task_0.7: GitHub Actions — ci.yml, release.yml, deploy-web.yml, deploy-api.yml, codeql.yml, dependabot.yml
  - task_0.7: Issue templates (bug, feature, dataset, config), PR template, CODEOWNERS, FUNDING.yml
  - task_0.7: SECURITY.md, CONTRIBUTING.md, SECRETS_REQUIRED.md
  - task_0.8: README.md — public-facing with quickstart, stack table, license section
  - task_0.8: data/registry.yaml — Tunisia/Morocco/Egypt/Jordan HBS+LFS+Findex seeded
  - task_0.8: reports/catalog.yaml — 3 Tunisia reports defined
  - task_0.8: infra/railway.toml + vercel.json
  - task_0.9: Tagged v0.1.0 locally
  - Python 3.11.15 installed via uv; gh CLI 2.92.0 installed via winget
- Decisions made: D-001 through D-004, D-G01 through D-G05
- Blockers:
  - B-001: gh CLI needs `gh auth login` (interactive — operator action required)
  - B-003: Node.js/pnpm not yet installed (not blocking until Phase 4)
- Ended at: task_0.1_push_to_github (waiting for gh auth)
- Next action: Operator runs `gh auth login`, then next session pushes repo + runs GitHub setup, then Phase 1

## Session 2026-04-30 00:00
- Started at: Phase 1, Task 1.1 (data pipeline scaffold)
- Completed:
  - task_1.1: packages/data-pipeline/ scaffolded — pyproject.toml, uv workspace, ruff/mypy config
  - task_1.2: SQLAlchemy 2.0 canonical schema — sources, datasets, variables, indicators tables
  - task_1.3: Alembic init + migration 001_initial_schema.py (reversible DDL)
  - task_1.4: data/registry.yaml already seeded in Phase 0 (TN/MA/EG/JO HBS+LFS+Findex)
  - task_1.5: NadaClient — search_catalog, get_dataset_metadata, get_ddi, download_data, retry backoff
  - task_1.6: DDI parser — lxml, namespace-aware, extracts var/label/type/universe/value_labels/sumStat
  - task_1.7: HBSAdapter, LFSAdapter, FindexAdapter — ingest() → canonical DataFrame
  - task_1.9: apply_disclosure(df, min_n=30) — nulls suppressed cells
  - task_1.10: compute_income_deciles, compute_employment_rate, compute_lfp_by_gender_age, compute_banking_access, compute_mobile_money_usage, compute_spending_by_category — all weighted, all disclosure-controlled
  - task_1.11: 43 tests, 76.6% coverage (passes 60% gate)
  - task_1.12: Tagged v0.2.0 locally, CHANGELOG updated
- Decisions made: (none new — all in prior session)
- Blockers:
  - B-001: gh CLI auth still needed before push
  - B-004: CLI package (`mi data ingest`) deferred to dedicated task
- Ended at: Phase 2, Task 2.1 (report generator scaffold)
- Next action: Build packages/report-generator — brand, charts, Jinja2 templates, LLM narrative
