# Launch Checklist — Maghreb Insights v1.0.0

Use this file before going live. Check each item — do not launch with unchecked items in the ⛔ sections.

---

## ⛔ Must-do before launch

### Infrastructure
- [ ] Domain `maghrebinsights.co` registered and DNS pointed to Vercel
- [ ] Vercel project created, `packages/web` deployed, env vars set (see SECRETS_REQUIRED.md)
- [ ] Railway project created, `packages/api` deployed, env vars set
- [ ] Supabase project created (region: EU West for GDPR), schema migrated via `alembic upgrade head`
- [ ] Redis instance provisioned on Railway
- [ ] Cloudflare R2 bucket `maghreb-insights-reports` created, CORS configured for API domain
- [ ] Minio local dev replaced by R2 in `.env.production`

### Payments
- [ ] Stripe account in live mode
- [ ] Stripe products created matching catalog.yaml prices ($799 / $2,400 / $5,000)
- [ ] Stripe webhook endpoint registered: `https://api.maghrebinsights.co/api/v1/webhooks/stripe`
- [ ] Webhook events enabled: `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`
- [ ] `STRIPE_WEBHOOK_SECRET` set in Railway env vars
- [ ] End-to-end test purchase with real card (use $1 product for sanity check, then refund)

### Email
- [ ] Resend account created, sending domain `maghrebinsights.co` verified (SPF + DKIM)
- [ ] DMARC record set: `v=DMARC1; p=reject; rua=mailto:dmarc@maghrebinsights.co`
- [ ] `RESEND_API_KEY` and `RESEND_FROM` set in Railway env vars
- [ ] Send test purchase confirmation email end-to-end

### Auth
- [ ] Supabase email provider configured (use Resend SMTP or Supabase built-in)
- [ ] Magic link redirect URL set to `https://maghrebinsights.co/dashboard`
- [ ] Test magic link sign-in flow end-to-end

### Reports
- [ ] At least one real report PDF generated and uploaded to R2
- [ ] R2 signed URL generated and tested (expires correctly)
- [ ] Sample PDF available at `/api/v1/reports/:slug/preview`

### SEO + Analytics
- [ ] Plausible Analytics account created, domain added, script tag in layout.tsx
- [ ] Google Search Console property verified
- [ ] Sitemap submitted to Google Search Console
- [ ] OG image visible when sharing a report URL on Slack/Twitter

### Monitoring
- [ ] Sentry project created (API + Web DSNs set in env vars)
- [ ] Railway health check pointed to `/healthz`
- [ ] Uptime monitoring configured (Better Uptime / UptimeRobot) for:
  - `https://maghrebinsights.co` (web)
  - `https://api.maghrebinsights.co/healthz` (API)

### Legal
- [ ] Terms of Service reviewed and dated correctly
- [ ] Privacy Policy reviewed and dated correctly
- [ ] Cookie notice visible on first visit (Supabase session cookie only)
- [ ] Refund policy linked from checkout flow

### Security
- [ ] All secrets in Railway/Vercel — none in repo
- [ ] `pnpm audit` clean (no high severity)
- [ ] Security headers verified: `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`
- [ ] Admin routes protected by role check (verify `/admin` returns 401 for anon)

---

## Should-do before launch

- [ ] Backup cron job scheduled in Railway (runs `infra/scripts/backup_postgres.sh` daily at 02:00 UTC)
- [ ] k6 smoke test passed: `k6 run infra/load-tests/smoke.js -e BASE_URL=https://api.maghrebinsights.co`
- [ ] k6 load test passed: p(95) < 2000ms catalog, error rate < 1%
- [ ] Stripe Customer Portal configured (billing, cancellation flows)
- [ ] `README.md` screenshots updated with live URL
- [ ] GitHub repo flipped public

---

## Launch day

- [ ] Merge all feature branches to `main`
- [ ] `git tag v1.0.0 && git push origin v1.0.0` — triggers GitHub Release workflow
- [ ] Post to Hacker News: "Show HN: Open source market intelligence engine for MENA emerging markets"
  - Title: `Show HN: Maghreb Insights — open source engine for MENA market intelligence reports`
  - URL: `https://github.com/MENA-intelligence-Platform`
  - Body template in `sales/templates/hn_post.md`
- [ ] Share on LinkedIn (personal + company page)
- [ ] Send first outbound sequence (default, step 1) to top-10 tier-A leads from `sales/leads.csv`
- [ ] Post in relevant Slack/Discord communities (MENA startups, Africa tech, emerging markets finance)

---

## Post-launch (Week 1)

- [ ] Monitor Sentry for new errors
- [ ] Check Plausible for traffic patterns
- [ ] Check Stripe dashboard for successful payments
- [ ] Respond to all inbound emails within 24h
- [ ] Follow up with HN thread

---

## Rollback plan

If a critical issue is found post-launch:

1. Vercel: instantly roll back to prior deployment from Vercel dashboard
2. Railway API: re-deploy previous Docker image from Railway dashboard
3. Database: run `infra/scripts/restore_postgres.sh <most-recent-backup>` on a staging instance first, then prod
4. Stripe: disable webhook endpoint in Stripe dashboard to stop processing new payments while fixing
