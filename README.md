# Maghreb Insights Platform

> **Buy our reports at [maghrebinsights.co](https://maghrebinsights.co)** — 50–80 page PDF market intelligence reports for Tunisia, Morocco, Egypt, and Jordan.

Open source engine for generating MENA market intelligence reports from World Bank Microdata and national statistics. The engine is MIT-licensed and free to run. The reports we publish are commercial.

[![CI](https://github.com/MENA-intelligence-Platform/platform/actions/workflows/ci.yml/badge.svg)](https://github.com/MENA-intelligence-Platform/platform/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## What it does

- Ingests household budget surveys, labor force surveys, and Findex microdata via the World Bank NADA API
- Computes weighted indicators with disclosure control (n ≥ 30)
- Generates 50–80 page PDF reports with charts, LLM-written narratives, and full source citations
- Sells reports via Stripe ($799 single / $2,400 quarterly sub / $5k+ custom)
- Ships open source (MIT) for the engine; the operator sells the outputs

## Coverage

Tunisia · Morocco · Egypt · Jordan *(Algeria, Lebanon, KSA, UAE planned for 2026)*

## Quickstart

```bash
# Prerequisites: Docker, uv, pnpm, Node 20
git clone https://github.com/MENA-intelligence-Platform/platform
cd platform
cp .env.example .env          # fill in your keys
docker-compose up -d           # postgres, redis, mailhog, minio
uv sync                        # Python deps
pnpm install                   # Node deps
uv run alembic upgrade head    # run DB migrations
pnpm dev                       # start Next.js dev server
```

Generate a report:

```bash
uv run mi data ingest tunisia hbs2021     # ingest data
uv run mi report generate consumer_spending_v1 tunisia 2024 --output ./out.pdf
```

## Stack

| Layer | Tech |
|-------|------|
| Data pipeline | Python 3.11, uv, SQLAlchemy 2.0, Alembic, pandas |
| Report generation | WeasyPrint, Jinja2, matplotlib, Claude claude-sonnet-4-6 |
| API | FastAPI, arq (Redis queue) |
| Web | Next.js 14 App Router, Tailwind, shadcn/ui |
| Database | PostgreSQL 16 (Supabase in prod) |
| Payments | Stripe |
| Storage | Cloudflare R2 |
| Email | Resend |
| Deploy | Vercel (web) + Railway (API/worker) |

## License

The **engine** (all code) is [MIT](LICENSE).
The **reports** we publish are proprietary — see [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md).

> "The engine is open source. The reports we publish are commercial — buy them at [maghrebinsights.co](https://maghrebinsights.co)."

## Want a custom report?

[Get in touch](https://maghrebinsights.co/contact) for custom country/sector cuts starting at $5,000.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). PRs welcome for new dataset adapters, FR/AR template translations, and bug fixes.
