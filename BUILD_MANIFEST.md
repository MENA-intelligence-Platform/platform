# BUILD MANIFEST — Maghreb Insights Platform

> **You are Claude Code. This document is your contract.**
> Read it fully before doing anything. Then execute autonomously across as many sessions as it takes. Do not stop to ask questions — pick sensible defaults, log every decision, and keep moving.

---

## 0. Mission

Build a production-grade MENA market intelligence platform that:
- Auto-generates 50–80 page PDF reports from World Bank Microdata + national statistics.
- Sells reports ($799 single / $2,400 quarterly sub / $5k+ custom) via Stripe.
- Ships open source (MIT) for the engine, while the operator sells the **outputs** (reports + hosted SaaS).
- Is upgradable forever — every change is versioned, changelogged, migration-safe.
- Resumes itself across sessions if credits / context run out.

**Brand placeholder:** `Maghreb Insights` — replace globally if `BRAND_NAME` env var is set.

---

## 1. Operating protocol (READ FIRST)

### 1.1 Autonomous mode
- **Never** ask the human a question unless it is a true blocker (missing API key, destructive action, license decision). For everything else: pick the best default, log it in `DECISIONS.md`, keep building.
- Default decisions to log: framework choice, dependency version, schema field, naming, pricing copy, color tweaks, etc.
- If something is ambiguous, choose the option that maximizes (a) shippability, (b) maintainability, (c) revenue speed — in that order.

### 1.2 Resume protocol
At the start of **every** session:

```bash
1. Read /BUILD_STATE.json — find current phase + next task
2. Read /BUILD_LOG.md — last 50 lines for context
3. Read /DECISIONS.md — to avoid contradicting past choices
4. git status && git log --oneline -20 — verify what's actually committed
5. Run pnpm test && pytest (if either exists) — verify nothing's broken
6. Resume from the next unchecked task in this manifest
```

At the end of every session (or when you detect ~85% context usage):

```bash
1. Commit all work with descriptive message
2. Update BUILD_STATE.json with current phase + next task + any blockers
3. Append session summary to BUILD_LOG.md (what was built, what's next, gotchas)
4. If a phase completed: bump version, update CHANGELOG.md
5. Push to git
```

### 1.3 The state files
Create these on first run, maintain them forever:

**`/BUILD_STATE.json`** — machine-readable progress:
```json
{
  "version": "0.1.0",
  "current_phase": "phase_1_bootstrap",
  "current_task": "task_1.3_init_postgres_schema",
  "completed_tasks": [],
  "blockers": [],
  "last_session_ended": "2026-04-30T14:00:00Z",
  "next_action": "Run alembic migration for canonical schema",
  "credits_warning": false
}
```

**`/BUILD_LOG.md`** — human-readable session diary. Append-only. Each session header:
```
## Session YYYY-MM-DD HH:MM
- Started at: <task>
- Completed: <list>
- Decisions made: <link to DECISIONS.md entries>
- Blockers: <any>
- Ended at: <task>
- Next action: <one sentence>
```

**`/DECISIONS.md`** — architecture decision records (ADR-lite). Each decision:
```
### D-001: <Title>
- Date: YYYY-MM-DD
- Context: <why this came up>
- Decision: <what you chose>
- Alternatives considered: <list>
- Reversible: yes/no
```

**`/CHANGELOG.md`** — Keep-a-Changelog format. Bump version on every phase completion.

### 1.4 Quality gates (block phase advancement)
A phase is **not done** until all of these pass:
- All new code has tests (pytest for Python, vitest for TS) — minimum 60% coverage.
- `pnpm lint && pnpm typecheck` clean (web).
- `ruff check && mypy --strict` clean (Python).
- `docker-compose up` boots cleanly from scratch.
- README section for the phase exists and is accurate.
- CHANGELOG entry written.
- Git tag pushed: `v0.X.0-phaseN`.

If a gate fails: fix it before moving on. Do not stack debt.

---

## 2. Architecture

### 2.1 Repo layout (monorepo, pnpm + uv workspaces)
```
/
├── BUILD_MANIFEST.md         # this file
├── BUILD_STATE.json          # resume state
├── BUILD_LOG.md              # session diary
├── DECISIONS.md              # ADRs
├── CHANGELOG.md              # versioned changes
├── README.md                 # public-facing
├── LICENSE                   # MIT for engine
├── LICENSE-COMMERCIAL.md     # for reports/hosted offering
├── docker-compose.yml
├── .env.example
├── .github/workflows/        # CI: test, lint, build, release
├── packages/
│   ├── data-pipeline/        # Python: ingest microdata
│   ├── report-generator/     # Python: PDF generation
│   ├── api/                  # FastAPI: orchestration + delivery
│   ├── web/                  # Next.js 14: marketing + portal
│   ├── shared-types/         # TS types generated from Pydantic
│   └── cli/                  # Python: ops CLI (`mi <command>`)
├── reports/
│   ├── templates/            # Jinja2 HTML templates
│   ├── catalog.yaml          # what reports exist + pricing
│   └── samples/              # generated samples for sales
├── data/
│   ├── registry.yaml         # country → dataset → indicators map
│   ├── raw/                  # gitignored: dropped microdata files
│   └── processed/            # gitignored: parquet outputs
├── infra/
│   ├── railway.toml
│   ├── vercel.json
│   └── migrations/           # alembic
└── sales/
    ├── leads.csv.example
    ├── templates/            # email variants
    └── sequences.yaml
```

### 2.2 Stack (locked — do not deviate without ADR)
- **Python 3.11+**, package manager: `uv`. Linter: `ruff`. Type checker: `mypy --strict`. Tests: `pytest` + `pytest-cov`.
- **Node 20+**, package manager: `pnpm`. Web: Next.js 14 App Router, Tailwind, shadcn/ui, TanStack Query.
- **DB:** PostgreSQL 16 (Supabase in prod, plain Postgres in docker-compose for local). ORM: SQLAlchemy 2.0 + Alembic.
- **Queue:** Redis + arq (Python async jobs).
- **Storage:** Cloudflare R2 (S3-compatible, use boto3).
- **Payments:** Stripe (Checkout Sessions + Customer Portal + Webhooks).
- **Email:** Resend.
- **AI:** Anthropic SDK, model `claude-sonnet-4-5` (latest stable Sonnet at build time — verify via product-self-knowledge skill before hardcoding).
- **PDF:** WeasyPrint primary, ReportLab fallback for complex tables.
- **Charts:** matplotlib + seaborn → SVG, embedded in HTML before WeasyPrint render.
- **Deploy:** Vercel (web), Railway (api + worker + redis), Supabase (postgres + auth).
- **CI:** GitHub Actions.
- **Versioning:** semver. Tag every phase completion.

### 2.3 Open source / commercial split
- **MIT (open):** all code in `/packages/*`, `/data/registry.yaml`, `/reports/templates/*`, infra configs, CLI. The engine is free.
- **Commercial license (sold):** generated PDF reports, the hosted maghrebinsights.co service, the lead database, the cold outreach sequences in `/sales/sequences.yaml`.
- Add `LICENSE` (MIT) + `LICENSE-COMMERCIAL.md` (proprietary, covers the `/reports/samples/`, `/sales/`, and operator-generated outputs) on day 1.
- README must clearly state: "The engine is open source. The reports we publish are commercial — buy them at maghrebinsights.co."

### 2.4 Upgradability rules
- **Database:** every schema change goes through Alembic. No raw `ALTER TABLE`. Migrations must be reversible.
- **Report templates:** versioned by filename (`consumer_spending_v1.html`, `_v2.html`). Old versions never deleted — past customers can re-download their exact version.
- **API:** version in URL (`/api/v1/...`). Breaking changes → `/api/v2/...`, never break v1.
- **Data registry:** YAML schema versioned with `schema_version: 1` field. Loader supports old versions.
- **Plugin pattern for new datasets:** dropping a new dataset adapter in `packages/data-pipeline/adapters/` should auto-register. No core code changes for adding a country.

---

## 3. Phases & atomic tasks

> Mark `[x]` when done. Commit after each task. Each task should be small enough to complete in <30 min of work.

### Phase 0 — Bootstrap (target: v0.1.0)
- [ ] 0.1 Init git repo, push to GitHub (private initially, public on v0.5.0 release).
- [ ] 0.2 Create all files in section 1.3 (state files, decisions, changelog, log).
- [ ] 0.3 Write `LICENSE` (MIT) + `LICENSE-COMMERCIAL.md`.
- [ ] 0.4 Set up pnpm workspace + uv workspace.
- [ ] 0.5 Write `.env.example` with every variable (annotated).
- [ ] 0.6 Write `docker-compose.yml`: postgres, redis, mailhog, minio (R2 substitute for local).
- [ ] 0.7 GitHub Actions: lint + test on PR; release workflow on tag push.
- [ ] 0.8 Write top-level README with quickstart.
- [ ] 0.9 Bump to v0.1.0, tag, update CHANGELOG.

### Phase 1 — Data pipeline (target: v0.2.0)
- [ ] 1.1 Scaffold `packages/data-pipeline/` with uv, pyproject.toml, ruff/mypy config.
- [ ] 1.2 Define canonical schema in SQLAlchemy: `indicators(country, year, indicator_code, segment_dim, segment_value, value, weight, sample_size, source_dataset_id, ingested_at)`. Plus `datasets`, `variables`, `sources` tables.
- [ ] 1.3 Alembic init + first migration.
- [ ] 1.4 Build `data/registry.yaml` with v1 schema. Seed with: Tunisia HBS, Morocco ENCDM, Egypt HIECS, Jordan HEIS, all four LFS, Findex 2021 for all four countries. For each: dataset_id, source URL, access type (open/restricted), key indicators list, expected file format.
- [ ] 1.5 NADA API client: `class NadaClient` — methods: `search_catalog`, `get_dataset_metadata`, `get_ddi`, `download_data` (where licensed). Handle auth via `NADA_API_KEY`. Retry with backoff.
- [ ] 1.6 DDI parser (XML → variable schema). Use `lxml`. Extract: variable name, label, type, value labels, universe, summary stats.
- [ ] 1.7 Adapter pattern: `BaseAdapter` ABC with `ingest(raw_path) -> pd.DataFrame` returning canonical schema. Implement `HBSAdapter`, `LFSAdapter`, `FindexAdapter`.
- [ ] 1.8 Manual ingestion path: `mi data ingest <country> <dataset>` reads from `data/raw/<country>/<dataset>/`, runs adapter, writes parquet to `data/processed/`, upserts to Postgres.
- [ ] 1.9 Disclosure control: utility `apply_disclosure(df, min_n=30)` that nulls cells with sample_size < threshold. All aggregations must pass through this.
- [ ] 1.10 Indicator computation library: `compute_income_deciles`, `compute_employment_rate`, `compute_lfp_by_gender_age`, `compute_banking_access`, `compute_mobile_money_usage`, `compute_spending_by_category`. All weighted, all disclosure-controlled.
- [ ] 1.11 Tests: synthetic dataset → known outputs. 70%+ coverage.
- [ ] 1.12 Bump v0.2.0, tag, changelog.

### Phase 2 — Report generator (target: v0.3.0)
- [ ] 2.1 Scaffold `packages/report-generator/`.
- [ ] 2.2 Brand assets: SVG logo (placeholder), color tokens in `brand.py` (navy `#0a2540`, gold `#d4a017`, grays). Typography: Inter for body, Source Serif Pro for headings (self-hosted).
- [ ] 2.3 Chart library: `charts.py` with `bar_horizontal`, `column_stacked`, `line_with_band`, `donut`, `choropleth_country`, `heatmap_segment`. All return SVG strings. All use brand palette. All include source caption + sample size note.
- [ ] 2.4 Jinja2 template engine setup. Base template: `_base.html` with cover, header/footer, page numbers, TOC macro, source citation macro.
- [ ] 2.5 Template `consumer_spending_v1.html`: cover → exec summary (LLM-generated) → demographics → income distribution → spending by category → regional splits → digital readiness → key implications → methodology → sources appendix → contact CTA.
- [ ] 2.6 Template `labor_market_v1.html`: similar structure, labor focus.
- [ ] 2.7 Template `digital_financial_inclusion_v1.html`: similar, fintech focus.
- [ ] 2.8 LLM narrative module: `narrate.py` — takes structured findings dict, calls Claude with strict prompt template, returns Markdown. Cache responses keyed on input hash (deterministic regen).
- [ ] 2.9 Deterministic PDF: set matplotlib seed, freeze fonts, set WeasyPrint metadata. Verify byte-identical output across two runs of same input.
- [ ] 2.10 Source trail: every chart + every number in the narrative carries a `source_id`. Methodology appendix auto-builds from collected source_ids.
- [ ] 2.11 Sample/watermarked variant: `--sample` flag → 8 pages only, "SAMPLE" diagonal watermark, "Buy full report" footer with link.
- [ ] 2.12 CLI: `mi report generate <template> <country> <year> [--output path] [--sample]`.
- [ ] 2.13 R2 uploader: `mi report publish <pdf>` → upload, return signed URL, register in DB.
- [ ] 2.14 First real deliverable: generate `Tunisia Consumer Spending & Financial Inclusion 2024.pdf` end-to-end. ~60 pages. If real Tunisia HBS data isn't accessible yet, generate from a documented synthetic dataset and clearly mark as "ILLUSTRATIVE — pending data access" on cover. Log this as blocker but do not stop.
- [ ] 2.15 Tests: snapshot test on PDF byte hash, content tests on intermediate HTML.
- [ ] 2.16 Bump v0.3.0, tag, changelog.

### Phase 3 — API (target: v0.4.0)
- [ ] 3.1 Scaffold `packages/api/` (FastAPI + uvicorn + arq).
- [ ] 3.2 Auth: Supabase JWT verification middleware. Admin role check via `is_admin` claim.
- [ ] 3.3 Models (SQLAlchemy): `users`, `orders`, `subscriptions`, `report_versions`, `downloads`, `leads`.
- [ ] 3.4 Endpoints (all under `/api/v1`):
  - `POST /reports/generate` (admin) → enqueue arq job
  - `GET /reports` → public catalog
  - `GET /reports/:slug` → public detail
  - `GET /reports/:id/download` → auth, ownership check, signed R2 URL
  - `GET /reports/:id/preview` → public, 8-page sample PDF
  - `POST /leads` → email capture (rate-limited)
  - `POST /webhooks/stripe` → handle `checkout.session.completed`, `customer.subscription.*`, signature verify
  - `GET /healthz`, `GET /readyz`
- [ ] 3.5 arq worker: `generate_report_task(template, country, year)` → calls report-generator, uploads, updates DB, sends email.
- [ ] 3.6 Resend integration: transactional emails (purchase confirmation, download link, subscription receipt).
- [ ] 3.7 OpenAPI spec auto-generated. Export to `packages/shared-types/` as TS types via `openapi-typescript`.
- [ ] 3.8 Rate limiting (slowapi), CORS, request logging (structlog).
- [ ] 3.9 Tests: TestClient covering all endpoints, webhook signature mock.
- [ ] 3.10 Bump v0.4.0, tag, changelog.

### Phase 4 — Web (target: v0.5.0 — first public-ready)
- [ ] 4.1 Scaffold `packages/web/` Next.js 14 App Router + Tailwind + shadcn/ui.
- [ ] 4.2 Design system: extend Tailwind with brand tokens. Components: `<Button>`, `<Card>`, `<PriceTag>`, `<ReportCard>`, `<SamplePreview>` (PDF.js render of preview).
- [ ] 4.3 Landing page (`/`): hero, problem statement, 3 sample report cards, pricing tiers (Single $799 / Quarterly Sub $2,400/yr / Custom $5k+), trust band (data sources logos), FAQ accordion, footer with email capture.
- [ ] 4.4 Reports catalog (`/reports`): server-rendered, filter by country + sector. Each card → detail page.
- [ ] 4.5 Report detail (`/reports/[slug]`): cover image, TOC, 2 sample pages embedded, "Buy now" → Stripe Checkout, schema.org Product markup, OG image (auto-generated chart).
- [ ] 4.6 Stripe Checkout integration: server action creates session, redirect, success/cancel pages.
- [ ] 4.7 Auth: Supabase magic links. `/login`, `/dashboard` protected.
- [ ] 4.8 Customer dashboard (`/dashboard`): purchased reports, download buttons, subscription status, billing portal link.
- [ ] 4.9 Admin (`/admin`, role-gated): trigger report generation, view orders, manage catalog YAML, view leads.
- [ ] 4.10 Insights blog (`/insights`): MDX-based, 1-page teaser per report auto-published from a CLI command (`mi blog publish <report-id>`).
- [ ] 4.11 SEO: sitemap.xml, robots.txt, per-page metadata, structured data, OG image generator route.
- [ ] 4.12 Analytics: Plausible (lightweight, EU-friendly). No GA.
- [ ] 4.13 Tests: vitest for utils, playwright smoke test for purchase flow.
- [ ] 4.14 Bump v0.5.0, tag, changelog. **Flip repo to public.**

### Phase 5 — Sales infrastructure (target: v0.6.0)
- [ ] 5.1 `sales/templates/`: 3 email variants (direct, pain-point, peer-credibility) — already drafted in chat history, encode as `.md` files with `{{firstName}}` etc.
- [ ] 5.2 `sales/sequences.yaml`: 3-touch cadence (day 0, day 4, day 10). Subjects, bodies, send conditions.
- [ ] 5.3 `sales/leads.csv.example`: 20 example rows with target criteria fields (company, name, email, title, country, sector, tier, source).
- [ ] 5.4 CLI: `mi sales send --csv leads.csv --sequence default --dry-run` → renders emails, no send. Production sends go through Instantly/Apollo via export, not direct SMTP from this app.
- [ ] 5.5 Sample report dispatcher: `mi sales sample --to email@x.com --report tunisia_consumer_2024` → generates fresh watermarked sample, emails via Resend with tracked link.
- [ ] 5.6 Lead capture endpoint already in API — verify wiring to Resend audience.
- [ ] 5.7 Bump v0.6.0, tag, changelog.

### Phase 6 — Production hardening (target: v1.0.0)
- [ ] 6.1 Sentry on api + web. Error budgets defined.
- [ ] 6.2 Backups: daily Postgres dump → R2, 30-day retention.
- [ ] 6.3 Secrets in Railway/Vercel, never in repo. Rotate doc in README.
- [ ] 6.4 Stripe live mode checklist: webhook signing secret, real prices in Stripe dashboard mirroring catalog.yaml, test full flow with real card.
- [ ] 6.5 Domain + email: maghrebinsights.co (or chosen brand), Google Workspace, SPF/DKIM/DMARC.
- [ ] 6.6 Legal pages: ToS, Privacy, Refund policy, Data sources & licensing notes.
- [ ] 6.7 Load test: k6 script, 100 concurrent on report download endpoint, must hold.
- [ ] 6.8 README final pass: badges, screenshots, quickstart, contributing guide, commercial license note.
- [ ] 6.9 Public launch checklist file `LAUNCH.md`.
- [ ] 6.10 Bump v1.0.0, tag, write release notes, announce.

---

## 4. Versioning + changelog protocol

- **Semver:** `MAJOR.MINOR.PATCH`.
  - PATCH: bug fixes, doc updates, no API/template changes.
  - MINOR: new feature, new report template, new dataset adapter — backward compatible.
  - MAJOR: breaking schema change, API v2, removing a template version.
- **Every phase = MINOR bump minimum.**
- **CHANGELOG.md** uses [Keep a Changelog](https://keepachangelog.com) format:
  ```
  ## [0.3.0] - 2026-05-XX
  ### Added
  - Report generator with 3 templates
  - Deterministic PDF output
  ### Changed
  - ...
  ### Fixed
  - ...
  ```
- **Git tags:** `v0.3.0`, plus phase tag `v0.3.0-phase2` for traceability.
- **Release notes:** GitHub Releases auto-populated from CHANGELOG via the release workflow.

### Self-upgrade mechanism
- Every release runs `mi migrate` on startup — applies any pending Alembic migrations + data registry schema migrations.
- Report templates use the version suffix; the catalog.yaml pins which version is "live" per report. Old purchases always download the version they bought.
- Web app shows a "What's new" link in the dashboard pulling from CHANGELOG.

---

## 5. Open source release strategy

- **Day 1:** repo private, MIT license file present.
- **v0.5.0:** flip public. Push to GitHub. Submit to Hacker News "Show HN: open source market intelligence engine for emerging markets".
- **README must include:**
  - What it is (engine + commercial reports).
  - "Buy our reports at <url>" CTA up top — this is how the open source funnel converts.
  - Quickstart to run locally.
  - "Want a custom country/sector?" — links to commercial inquiry form.
  - Contributing guide: PRs welcome for new dataset adapters.
- **Don't open source:** lead lists, sales sequences with timing, generated final-version reports.

---

## 6. Defaults locked in (no need to ask)

| Question | Answer |
|---|---|
| Brand name | Maghreb Insights (override via `BRAND_NAME` env) |
| Domain | maghrebinsights.co (operator must register) |
| Pricing | $799 single / $2,400 quarterly / $5,000 custom floor |
| First country | Tunisia |
| First report | Consumer Spending & Financial Inclusion 2024 |
| Currency | USD primary, EUR + TND on landing page only |
| Languages | English v1; French v1.5; Arabic v2.0 |
| License engine | MIT |
| License reports | All Rights Reserved, commercial |
| Auth | Supabase magic link, no passwords |
| Email | Resend |
| Analytics | Plausible |
| Sentry org | will create |
| Disclosure threshold | n ≥ 30 per cell |
| LLM model | claude-sonnet-4-5 (verify via product-self-knowledge skill before final commit) |

---

## 7. Blocker handling

If you hit a true blocker (need API key, need destructive action approval, ambiguous legal question), do this:

1. Add to `BUILD_STATE.json["blockers"]` with: `{id, task, description, what_you_need, workaround_used}`.
2. Pick a **non-blocking workaround** (synthetic data, test mode, mock).
3. Continue building. Never stop.
4. Surface blockers in the next session start by listing them.

---

## 8. Session shutdown protocol

When approaching context limit (~85%) or completing a task:

```
1. Run all quality gates for current scope
2. git add -A && git commit -m "<phase>: <what was done>"
3. Update BUILD_STATE.json (current_phase, current_task, next_action)
4. Append to BUILD_LOG.md (session summary)
5. If phase done: bump version, write CHANGELOG entry, git tag
6. git push
7. Final message to operator: "Session ended at <task>. Next session resumes at <next_task>. Blockers: <count>."
```

---

## 9. Final notes

- **Speed over perfection** until v1.0.0. Ship the ugly version, iterate.
- **Every commit message** starts with phase + task: `phase2.task2.5: implement consumer_spending template`.
- **Every PR** (if working in branches) references the manifest task ID.
- **Operator is in Tunisia** — keep timezone-aware (`Africa/Tunis`).
- **Money is the goal.** When trading off, choose what gets to a sellable report fastest.

---

**Begin Phase 0, Task 0.1. Do not summarize this manifest back. Just start building. Confirm only by writing your first commit.**
