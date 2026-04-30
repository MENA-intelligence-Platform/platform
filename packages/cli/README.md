# mi — Maghreb Insights CLI

Operator CLI for the Maghreb Insights platform.

## Commands

- `mi data ingest <country> <dataset>` — ingest raw microdata
- `mi report generate <template> <country> <year>` — generate PDF report
- `mi report publish <pdf>` — upload to R2 and register in catalog
- `mi sales send --csv leads.csv --sequence default --dry-run` — preview outbound emails
- `mi sales sample --to email --report <slug>` — dispatch watermarked sample

## Install

```bash
uv pip install -e packages/cli
```
