# GITHUB SETUP MANIFEST — MENA-intelligence-Platform

> **You are Claude Code.** The operator has authenticated `gh` CLI for the org `MENA-intelligence-Platform`. Execute this manifest end-to-end. Do not ask questions. Pick sensible defaults, log decisions to `DECISIONS.md`, keep moving.

---

## 0. Pre-flight checks

```bash
gh auth status                              # must show authenticated
gh api user                                  # confirm identity
gh api orgs/MENA-intelligence-Platform      # confirm org access
gh extension install github/gh-actions-cache 2>/dev/null || true
```

If any check fails: log to `BUILD_STATE.json["blockers"]`, attempt remaining tasks that don't require that perm, surface at end.

---

## 1. Org-level configuration

### 1.1 Org settings (via API)
```bash
# Default repo permissions: read for members
gh api -X PATCH orgs/MENA-intelligence-Platform \
  -f default_repository_permission=read \
  -f members_can_create_repositories=false \
  -f members_can_create_public_repositories=false \
  -f members_can_create_private_repositories=false \
  -f members_can_create_internal_repositories=false \
  -f members_can_fork_private_repositories=false \
  -f web_commit_signoff_required=false \
  -f has_organization_projects=true \
  -f has_repository_projects=true
```

### 1.2 Security settings
```bash
# Enforce 2FA for all members
gh api -X PATCH orgs/MENA-intelligence-Platform \
  -f two_factor_requirement_enabled=true || echo "Operator must enable 2FA on personal account first"

# Enable dependency graph + Dependabot alerts org-wide
gh api -X PATCH /orgs/MENA-intelligence-Platform \
  -f dependabot_alerts_enabled_for_new_repositories=true \
  -f dependabot_security_updates_enabled_for_new_repositories=true \
  -f dependency_graph_enabled_for_new_repositories=true \
  -f secret_scanning_enabled_for_new_repositories=true \
  -f secret_scanning_push_protection_enabled_for_new_repositories=true
```

### 1.3 Enable discussions
```bash
# Manual via UI may be required — log if API unavailable:
echo "Visit https://github.com/organizations/MENA-intelligence-Platform/settings/discussions to enable" >> BUILD_LOG.md
```

---

## 2. Create main repo

### 2.1 Repo creation
```bash
# Decision D-XXX: start PUBLIC if billing unresolved (free Actions). Otherwise PRIVATE until v0.5.0.
# Check billing status — if unresolved, default PUBLIC.

VISIBILITY="public"  # change to "private" only if billing confirmed

gh repo create MENA-intelligence-Platform/platform \
  --$VISIBILITY \
  --description "Open source MENA market intelligence engine. Reports sold at maghrebinsights.co" \
  --homepage "https://maghrebinsights.co" \
  --add-readme=false \
  --license=mit \
  --gitignore=Node
```

### 2.2 Repo settings
```bash
REPO=MENA-intelligence-Platform/platform

gh api -X PATCH repos/$REPO \
  -F has_issues=true \
  -F has_projects=true \
  -F has_wiki=false \
  -F has_discussions=true \
  -F allow_squash_merge=true \
  -F allow_merge_commit=false \
  -F allow_rebase_merge=true \
  -F allow_auto_merge=true \
  -F delete_branch_on_merge=true \
  -F allow_update_branch=true \
  -F squash_merge_commit_title=PR_TITLE \
  -F squash_merge_commit_message=PR_BODY
```

### 2.3 Topics (discoverability for open source launch)
```bash
gh api -X PUT repos/$REPO/topics \
  -f names='["mena","market-intelligence","fintech","emerging-markets","open-source","python","nextjs","report-generation","microdata","world-bank-data","tunisia","morocco","egypt","jordan","data-pipeline","pdf-generation"]'
```

---

## 3. Branch protection

### 3.1 Protect `main`
```bash
gh api -X PUT repos/$REPO/branches/main/protection \
  -F required_status_checks='{"strict":true,"contexts":["lint","test-python","test-web","build"]}' \
  -F enforce_admins=false \
  -F required_pull_request_reviews='{"dismiss_stale_reviews":true,"required_approving_review_count":0,"require_code_owner_reviews":false}' \
  -F restrictions=null \
  -F required_linear_history=true \
  -F allow_force_pushes=false \
  -F allow_deletions=false \
  -F required_conversation_resolution=true \
  -F lock_branch=false \
  -F allow_fork_syncing=true
```

> **Note:** `required_approving_review_count=0` because solo founder. Bump to 1 when teammates join.

### 3.2 Auto-delete merged branches: already set above.

---

## 4. Secrets & variables

### 4.1 Repo secrets (operator must populate values via UI — script writes placeholders + instructions)

```bash
# Create empty secrets so workflows don't fail validation
declare -A SECRETS=(
  ["NADA_API_KEY"]="World Bank Microdata Library API key"
  ["ANTHROPIC_API_KEY"]="Anthropic API key for narrative generation"
  ["STRIPE_SECRET_KEY"]="Stripe secret key (sk_test_ or sk_live_)"
  ["STRIPE_WEBHOOK_SECRET"]="Stripe webhook signing secret"
  ["RESEND_API_KEY"]="Resend transactional email API key"
  ["SUPABASE_URL"]="Supabase project URL"
  ["SUPABASE_ANON_KEY"]="Supabase anon/public key"
  ["SUPABASE_SERVICE_ROLE_KEY"]="Supabase service role key (server-only)"
  ["R2_ACCOUNT_ID"]="Cloudflare R2 account ID"
  ["R2_ACCESS_KEY_ID"]="Cloudflare R2 access key ID"
  ["R2_SECRET_ACCESS_KEY"]="Cloudflare R2 secret access key"
  ["R2_BUCKET"]="Cloudflare R2 bucket name (e.g. maghreb-reports)"
  ["VERCEL_TOKEN"]="Vercel deployment token"
  ["VERCEL_ORG_ID"]="Vercel org ID"
  ["VERCEL_PROJECT_ID"]="Vercel project ID for /web"
  ["RAILWAY_TOKEN"]="Railway deployment token for /api worker"
  ["SENTRY_DSN"]="Sentry DSN for error tracking"
  ["SENTRY_AUTH_TOKEN"]="Sentry auth token for source map upload"
  ["PLAUSIBLE_DOMAIN"]="Plausible analytics domain"
)

# Write a SECRETS_REQUIRED.md file the operator can fill in
{
  echo "# Required Secrets — Set via GitHub UI or gh CLI"
  echo ""
  echo "Set each via: \`gh secret set <NAME> --repo $REPO\`"
  echo "Or visit: https://github.com/$REPO/settings/secrets/actions"
  echo ""
  for key in "${!SECRETS[@]}"; do
    echo "- **$key** — ${SECRETS[$key]}"
  done
} > SECRETS_REQUIRED.md

git add SECRETS_REQUIRED.md
git commit -m "docs: add required secrets reference"
```

### 4.2 Repo variables (non-sensitive)
```bash
gh variable set BRAND_NAME --body "Maghreb Insights" --repo $REPO
gh variable set BRAND_DOMAIN --body "maghrebinsights.co" --repo $REPO
gh variable set DEFAULT_CURRENCY --body "USD" --repo $REPO
gh variable set DISCLOSURE_THRESHOLD --body "30" --repo $REPO
gh variable set ANTHROPIC_MODEL --body "claude-sonnet-4-5" --repo $REPO
```

### 4.3 Environments (for deploy gating)
```bash
# Production environment — requires manual approval for deploy
gh api -X PUT repos/$REPO/environments/production \
  -F wait_timer=0 \
  -F deployment_branch_policy='{"protected_branches":true,"custom_branch_policies":false}'

# Staging — auto-deploys from main
gh api -X PUT repos/$REPO/environments/staging \
  -F wait_timer=0 \
  -F deployment_branch_policy=null
```

---

## 5. GitHub Actions workflows

Write these files in `.github/workflows/` and commit:

### 5.1 `ci.yml` — runs on PR + main push
```yaml
name: CI
on:
  pull_request:
  push:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - uses: pnpm/action-setup@v3
        with: { version: 9 }
      - uses: actions/setup-node@v4
        with: { node-version: 20, cache: pnpm }
      - run: uv sync --all-extras
      - run: pnpm install --frozen-lockfile
      - run: uv run ruff check .
      - run: uv run mypy --strict packages/
      - run: pnpm lint
      - run: pnpm typecheck

  test-python:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env: { POSTGRES_PASSWORD: postgres, POSTGRES_DB: test }
        ports: ["5432:5432"]
        options: --health-cmd pg_isready --health-interval 10s
      redis:
        image: redis:7
        ports: ["6379:6379"]
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - run: uv sync --all-extras
      - run: uv run pytest --cov=packages --cov-report=xml --cov-fail-under=60
      - uses: codecov/codecov-action@v4
        with: { token: ${{ secrets.CODECOV_TOKEN }} }
        continue-on-error: true

  test-web:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v3
        with: { version: 9 }
      - uses: actions/setup-node@v4
        with: { node-version: 20, cache: pnpm }
      - run: pnpm install --frozen-lockfile
      - run: pnpm --filter @mi/web test

  build:
    runs-on: ubuntu-latest
    needs: [lint, test-python, test-web]
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v3
        with: { version: 9 }
      - uses: actions/setup-node@v4
        with: { node-version: 20, cache: pnpm }
      - run: pnpm install --frozen-lockfile
      - run: pnpm --filter @mi/web build
        env:
          NEXT_PUBLIC_API_URL: http://localhost:8000
```

### 5.2 `release.yml` — runs on tag push
```yaml
name: Release
on:
  push:
    tags: ['v*.*.*']

jobs:
  release:
    runs-on: ubuntu-latest
    permissions: { contents: write }
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - name: Extract changelog entry
        id: changelog
        run: |
          VERSION=${GITHUB_REF#refs/tags/v}
          awk "/## \[$VERSION\]/,/## \[/" CHANGELOG.md | sed '$d' > RELEASE_NOTES.md
      - uses: softprops/action-gh-release@v2
        with:
          body_path: RELEASE_NOTES.md
          draft: false
          prerelease: ${{ contains(github.ref, 'rc') || contains(github.ref, 'beta') }}
```

### 5.3 `deploy-web.yml` — deploys /web to Vercel on main
```yaml
name: Deploy Web
on:
  push:
    branches: [main]
    paths: ['packages/web/**', '.github/workflows/deploy-web.yml']

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v4
      - uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          vercel-args: '--prod'
          working-directory: ./packages/web
```

### 5.4 `deploy-api.yml` — deploys /api to Railway
```yaml
name: Deploy API
on:
  push:
    branches: [main]
    paths: ['packages/api/**', 'packages/data-pipeline/**', 'packages/report-generator/**']

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v4
      - uses: bervProject/railway-deploy@main
        with:
          railway_token: ${{ secrets.RAILWAY_TOKEN }}
          service: api
```

### 5.5 `dependabot.yml` (in `.github/`)
```yaml
version: 2
updates:
  - package-ecosystem: pip
    directory: "/"
    schedule: { interval: weekly }
    open-pull-requests-limit: 5
  - package-ecosystem: npm
    directory: "/"
    schedule: { interval: weekly }
    open-pull-requests-limit: 5
  - package-ecosystem: github-actions
    directory: "/"
    schedule: { interval: monthly }
```

### 5.6 `codeql.yml` — security scanning
```yaml
name: CodeQL
on:
  push: { branches: [main] }
  pull_request: { branches: [main] }
  schedule: [{ cron: '0 6 * * 1' }]

jobs:
  analyze:
    runs-on: ubuntu-latest
    permissions: { security-events: write, contents: read }
    strategy:
      matrix: { language: [python, javascript-typescript] }
    steps:
      - uses: actions/checkout@v4
      - uses: github/codeql-action/init@v3
        with: { languages: ${{ matrix.language }} }
      - uses: github/codeql-action/analyze@v3
```

---

## 6. Issue & PR templates

### 6.1 `.github/ISSUE_TEMPLATE/bug.yml`
```yaml
name: Bug report
description: Report a defect
labels: [bug, triage]
body:
  - type: textarea
    attributes: { label: What happened, description: Clear description }
    validations: { required: true }
  - type: textarea
    attributes: { label: Reproduction steps }
    validations: { required: true }
  - type: textarea
    attributes: { label: Expected behavior }
  - type: input
    attributes: { label: Version, description: "From CHANGELOG.md or git tag" }
  - type: dropdown
    attributes:
      label: Component
      options: [data-pipeline, report-generator, api, web, cli, infra, docs]
```

### 6.2 `.github/ISSUE_TEMPLATE/feature.yml`
```yaml
name: Feature request
description: Propose new functionality
labels: [enhancement, triage]
body:
  - type: textarea
    attributes: { label: Problem }
    validations: { required: true }
  - type: textarea
    attributes: { label: Proposed solution }
  - type: dropdown
    attributes:
      label: Component
      options: [data-pipeline, report-generator, api, web, cli, infra, docs]
```

### 6.3 `.github/ISSUE_TEMPLATE/dataset.yml`
```yaml
name: New dataset adapter
description: Request or contribute support for a new microdata source
labels: [dataset, enhancement]
body:
  - type: input
    attributes: { label: Country }
    validations: { required: true }
  - type: input
    attributes: { label: Dataset name (e.g. HBS, LFS, Findex) }
    validations: { required: true }
  - type: input
    attributes: { label: Years available }
  - type: input
    attributes: { label: NADA catalog URL or source }
  - type: dropdown
    attributes:
      label: Access type
      options: [open, registration-required, application-required, restricted]
```

### 6.4 `.github/PULL_REQUEST_TEMPLATE.md`
```markdown
## What
<!-- Brief description -->

## Why
<!-- Linked issue or BUILD_MANIFEST task ID -->

## Manifest task
<!-- e.g. phase2.task2.5 -->

## Checklist
- [ ] Tests added/updated
- [ ] CHANGELOG.md updated under [Unreleased]
- [ ] Docs updated if behavior changed
- [ ] Migration added if schema changed
- [ ] No secrets committed
```

### 6.5 `.github/ISSUE_TEMPLATE/config.yml`
```yaml
blank_issues_enabled: false
contact_links:
  - name: Buy a report
    url: https://maghrebinsights.co/reports
    about: Looking for MENA market data? Browse our catalog.
  - name: Custom research inquiry
    url: https://maghrebinsights.co/contact
    about: Need a custom country/sector cut? Get in touch.
  - name: Discussions
    url: https://github.com/MENA-intelligence-Platform/platform/discussions
    about: Questions, ideas, or general talk
```

---

## 7. Repo docs

### 7.1 `.github/CODEOWNERS`
```
* @<operator-github-handle>
```
> Replace `<operator-github-handle>` with the actual handle from `gh api user --jq .login`.

### 7.2 `SECURITY.md`
```markdown
# Security Policy

## Reporting

Email security@maghrebinsights.co with details. Do not open public issues for vulnerabilities.

We acknowledge within 48 hours and aim to patch critical issues within 7 days.

## Scope

In scope: data leakage in generated reports, auth bypass on /api, payment flow vulnerabilities, secret exposure.
Out of scope: rate limiting on public endpoints, missing security headers on marketing pages.

## Disclosure

Coordinated disclosure preferred. Public CVE filed after patch ships.
```

### 7.3 `CONTRIBUTING.md`
```markdown
# Contributing

Thanks for your interest. The engine is MIT — contributions welcome.
The reports we publish are commercial — those are not in scope for community contributions.

## Setup
1. `git clone && cd platform`
2. `cp .env.example .env`
3. `docker-compose up -d`
4. `uv sync && pnpm install`
5. `uv run alembic upgrade head`
6. `pnpm dev`

## Workflow
- Branch from main: `feat/<short-name>` or `fix/<short-name>`
- Open PR against main
- CI must pass
- Update CHANGELOG.md under [Unreleased]
- Reference manifest task ID in PR description if applicable

## What we'd love
- New dataset adapters (see ISSUE_TEMPLATE/dataset.yml)
- Translations of report templates (FR, AR)
- Bug fixes
- Performance improvements

## What we won't merge
- Generated reports (those are commercial output)
- Sales sequences with timing/contacts
- Anything that breaks deterministic PDF output
```

### 7.4 `.github/FUNDING.yml` (drives commercial CTA)
```yaml
custom: ['https://maghrebinsights.co/reports']
```

---

## 8. Org-level files (special `.github` repo)

```bash
gh repo create MENA-intelligence-Platform/.github --public \
  --description "Org-wide defaults" --add-readme=false
```

Add `profile/README.md` (org landing page):
```markdown
# MENA Intelligence Platform

Open source market intelligence engine for the Middle East & North Africa.

We turn World Bank Microdata + national statistics into actionable PDF reports for fintechs, FMCG, VCs, and consultancies entering MENA markets.

## What's free
The engine. Run it yourself: [platform](https://github.com/MENA-intelligence-Platform/platform)

## What's paid
The reports we publish, kept current quarterly. Browse: **[maghrebinsights.co](https://maghrebinsights.co)**

## Coverage
🇹🇳 Tunisia · 🇲🇦 Morocco · 🇪🇬 Egypt · 🇯🇴 Jordan
(Algeria, Lebanon, KSA, UAE planned for 2026)
```

---

## 9. Project board (Kanban)

```bash
# Create org-level project
gh project create --owner MENA-intelligence-Platform --title "Platform Roadmap" --format json

# Default columns: Backlog, In Progress, Review, Done
# Operator can add issues/PRs manually or via gh project item-add
```

---

## 10. Final checklist

After all of the above, verify:

```bash
# Repo exists, is correct visibility
gh repo view MENA-intelligence-Platform/platform --json name,visibility,description

# Branch protection active
gh api repos/MENA-intelligence-Platform/platform/branches/main/protection --jq '.required_status_checks.contexts'

# Secrets list (won't show values)
gh secret list --repo MENA-intelligence-Platform/platform

# Workflows present
ls -la .github/workflows/

# All committed
git status
git log --oneline -10
```

Then commit and push:
```bash
git add .github SECRETS_REQUIRED.md SECURITY.md CONTRIBUTING.md
git commit -m "chore(github): full org + repo configuration"
git push
```

---

## 11. Decision log entries to write

Append these to `DECISIONS.md` after execution:

- **D-G01**: Repo visibility chosen (`public` if billing unresolved, `private` otherwise) and why.
- **D-G02**: Branch protection requires 0 reviewers (solo founder phase).
- **D-G03**: Squash merge only, linear history enforced.
- **D-G04**: Two GitHub environments (`production` requires approval, `staging` auto-deploys).
- **D-G05**: Org `.github` repo created for landing page + org-wide defaults.

---

## 12. Operator handoff

After execution, output a single message:

```
GitHub setup complete.

Repo: https://github.com/MENA-intelligence-Platform/platform (visibility: <public|private>)
Org page: https://github.com/MENA-intelligence-Platform

ACTION REQUIRED FROM YOU:
1. Set secrets listed in SECRETS_REQUIRED.md
2. Resolve billing if private repos needed: https://github.com/settings/billing
3. Create Vercel + Railway + Supabase + Stripe + Resend + Cloudflare R2 + Anthropic + Sentry accounts
4. Run `gh secret set <NAME> --repo MENA-intelligence-Platform/platform` for each
5. Trigger first deploy by pushing any commit

Resuming BUILD_MANIFEST.md Phase 0 next.
```

---

**Begin. Do not summarize this manifest. Just execute.**
