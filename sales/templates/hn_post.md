---
variant: launch
type: hn_show
title: "Show HN: Maghreb Insights — open source engine for MENA market intelligence reports"
---

**What it is:** An open source (MIT) engine that ingests World Bank Microdata (household surveys, LFS, Findex) and generates 50–80 page PDF market intelligence reports — with weighted indicator computation, disclosure control, SVG charts, and LLM-written narratives.

**The problem it solves:** Getting reliable consumer spending, employment, or financial inclusion data for Tunisia, Morocco, Egypt, or Jordan currently costs $40k+ via consultants or takes months of DIY microdata wrangling. We think that's absurd. The underlying survey data is freely available from the World Bank. We just built the pipeline to turn it into a usable report.

**The business model:** The engine is MIT. We publish reports at $799 each at maghrebinsights.co. If you want to self-host and generate your own reports, you can — the quickstart takes about 20 minutes. The commercial value we provide is (a) doing the wrangling for you, (b) maintaining the pipeline as new survey waves drop, and (c) the LLM narratives and quality control.

**What's in the repo:**
- `packages/data-pipeline/` — World Bank NADA API client, DDI XML parser, HBS/LFS/Findex adapters, weighted indicator library
- `packages/report-generator/` — WeasyPrint + Jinja2 engine, matplotlib charts (deterministic SVG), Anthropic narrative module
- `packages/api/` — FastAPI orchestration, Stripe webhooks, arq job queue
- `packages/web/` — Next.js 14 marketing site and customer portal
- `packages/cli/` — `mi data ingest`, `mi report generate`, `mi sales send` operator CLI

**Tech choices worth noting:**
- Charts are deterministic (fixed matplotlib seed + svg.hashsalt) — identical inputs produce byte-identical PDFs
- Disclosure control built in: cells with n < 30 are suppressed before any number reaches the report
- The whole thing runs locally with `docker-compose up -d`

GitHub: https://github.com/MENA-intelligence-Platform/platform
Reports: https://maghrebinsights.co/reports

Happy to answer questions about the data pipeline, the Jinja2 → WeasyPrint report flow, or the NADA API quirks.
