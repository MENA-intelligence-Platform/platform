# Required Secrets — Set via GitHub UI or gh CLI

Set each via: `gh secret set <NAME> --repo MENA-intelligence-Platform/platform`
Or visit: https://github.com/MENA-intelligence-Platform/platform/settings/secrets/actions

| Secret | Description |
|--------|-------------|
| `NADA_API_KEY` | World Bank Microdata Library API key |
| `ANTHROPIC_API_KEY` | Anthropic API key for narrative generation |
| `STRIPE_SECRET_KEY` | Stripe secret key (`sk_test_...` or `sk_live_...`) |
| `STRIPE_WEBHOOK_SECRET` | Stripe webhook signing secret (`whsec_...`) |
| `RESEND_API_KEY` | Resend transactional email API key |
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_ANON_KEY` | Supabase anon/public key |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key (server-only) |
| `R2_ACCOUNT_ID` | Cloudflare R2 account ID |
| `R2_ACCESS_KEY_ID` | Cloudflare R2 access key ID |
| `R2_SECRET_ACCESS_KEY` | Cloudflare R2 secret access key |
| `R2_BUCKET` | Cloudflare R2 bucket name (e.g. `maghreb-reports`) |
| `VERCEL_TOKEN` | Vercel deployment token |
| `VERCEL_ORG_ID` | Vercel org ID |
| `VERCEL_PROJECT_ID` | Vercel project ID for `/packages/web` |
| `RAILWAY_TOKEN` | Railway deployment token for API + worker |
| `SENTRY_DSN` | Sentry DSN for error tracking |
| `SENTRY_AUTH_TOKEN` | Sentry auth token for source map upload |
| `PLAUSIBLE_DOMAIN` | Plausible analytics domain |
| `CODECOV_TOKEN` | Codecov token (optional, for coverage reporting) |

## Repo Variables (non-sensitive, set via gh variable set)

```bash
REPO=MENA-intelligence-Platform/platform
gh variable set BRAND_NAME --body "Maghreb Insights" --repo $REPO
gh variable set BRAND_DOMAIN --body "maghrebinsights.co" --repo $REPO
gh variable set DEFAULT_CURRENCY --body "USD" --repo $REPO
gh variable set DISCLOSURE_THRESHOLD --body "30" --repo $REPO
gh variable set ANTHROPIC_MODEL --body "claude-sonnet-4-6" --repo $REPO
```
