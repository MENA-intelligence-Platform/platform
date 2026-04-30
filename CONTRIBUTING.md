# Contributing

Thanks for your interest. The engine is MIT — contributions welcome.
The reports we publish are commercial — those are not in scope for community contributions.

## Setup

```bash
git clone https://github.com/MENA-intelligence-Platform/platform && cd platform
cp .env.example .env
docker-compose up -d
uv sync && pnpm install
uv run alembic upgrade head
pnpm dev
```

## Workflow

- Branch from main: `feat/<short-name>` or `fix/<short-name>`
- Open PR against main
- CI must pass
- Update `CHANGELOG.md` under `[Unreleased]`
- Reference manifest task ID in PR description if applicable

## What we'd love

- New dataset adapters (see `.github/ISSUE_TEMPLATE/dataset.yml`)
- Translations of report templates (FR, AR)
- Bug fixes
- Performance improvements

## What we won't merge

- Generated reports (those are commercial output)
- Sales sequences with timing/contacts
- Anything that breaks deterministic PDF output
- New dependencies without a clear reason
