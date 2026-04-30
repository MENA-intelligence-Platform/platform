# Contributing to Maghreb Insights Platform

The engine is MIT-licensed — contributions to the code are welcome. The reports we publish are commercial and not in scope for community contributions.

## What we especially want

- **New dataset adapters** (`packages/data-pipeline/adapters/`) — new household survey or LFS formats for any MENA country
- **New country coverage** — entries in `data/registry.yaml` + a matching adapter
- **French / Arabic template translations** — HTML report templates in `reports/templates/`
- **Test coverage improvements** — especially on the data pipeline and report generator
- **Bug fixes** — open an issue first for non-trivial changes

## What we do not accept

- Changes to generated report content (commercial outputs)
- Changes to `sales/` directory contents
- New features without tests
- Dependencies without justification

## Development setup

```bash
git clone https://github.com/MENA-intelligence-Platform/platform
cd platform
cp .env.example .env
docker-compose up -d
uv sync && pnpm install
uv run alembic upgrade head
uv run pytest                          # Python tests
pnpm --filter @mi/web test             # TypeScript tests
```

## Adding a new dataset adapter

1. Create `packages/data-pipeline/src/data_pipeline/adapters/<name>.py`
2. Extend `BaseAdapter` — implement `ingest(raw_path) -> pd.DataFrame`
3. Return a DataFrame with exactly the columns in `BaseAdapter.REQUIRED_COLUMNS`
4. Add the adapter entry to `data/registry.yaml` under the appropriate country
5. Add tests in `packages/data-pipeline/tests/test_adapters/`
6. Verify `uv run pytest --cov=data_pipeline` stays above 60%

## Pull request checklist

- [ ] Tests added for new functionality
- [ ] `ruff check && mypy --strict` pass (Python)
- [ ] `pnpm lint && pnpm typecheck` pass (TypeScript)
- [ ] `CHANGELOG.md` updated under `[Unreleased]`
- [ ] PR title format: `feat(1.7): add Algeria LFS adapter` (manifest task ID in parentheses)

## Workflow

- Branch from `main`: `feat/<short-name>` or `fix/<short-name>`
- Open PR against `main` — CI must pass
- Reference manifest task ID in PR description if applicable

## Code of conduct

Be respectful. Contributors from the MENA region are especially welcome.
