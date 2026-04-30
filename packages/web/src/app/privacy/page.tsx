import type { Metadata } from "next";
import { NavBar } from "@/components/NavBar";
import { Footer } from "@/components/Footer";

export const metadata: Metadata = {
  title: "Privacy Policy",
  robots: { index: true, follow: true },
};

export default function PrivacyPage() {
  return (
    <>
      <NavBar />
      <div className="mx-auto max-w-3xl px-4 py-16">
        <h1 className="text-3xl font-bold text-navy">Privacy Policy</h1>
        <p className="mt-2 text-sm text-muted-foreground">Last updated: April 30, 2026</p>

        <div className="mt-8 space-y-8 text-sm leading-relaxed text-foreground/80">

          <section>
            <h2 className="text-lg font-semibold text-navy">1. What we collect</h2>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li><strong>Account data:</strong> email address (via Supabase Auth magic link).</li>
              <li><strong>Purchase data:</strong> Stripe customer ID, order amount, report slug — no card numbers (handled by Stripe).</li>
              <li><strong>Lead capture:</strong> email address and optional company name if you subscribe to our newsletter.</li>
              <li><strong>Usage analytics:</strong> page views and click events via Plausible Analytics (cookieless, GDPR-compliant, no cross-site tracking).</li>
              <li><strong>Error logs:</strong> stack traces via Sentry. Email addresses are stripped before transmission.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">2. How we use it</h2>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li>To deliver purchased reports and send download links.</li>
              <li>To send transactional emails (purchase confirmation, subscription receipts).</li>
              <li>To send marketing emails if you opt in — unsubscribe any time.</li>
              <li>To improve the Service based on aggregated usage data.</li>
            </ul>
            <p className="mt-2">We do not sell your data. We do not use your data for ad targeting.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">3. Third-party processors</h2>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li><strong>Supabase</strong> — authentication and database (EU region). <a href="https://supabase.com/privacy" className="underline text-navy">Privacy policy</a>.</li>
              <li><strong>Stripe</strong> — payment processing. <a href="https://stripe.com/privacy" className="underline text-navy">Privacy policy</a>.</li>
              <li><strong>Resend</strong> — transactional email. <a href="https://resend.com/privacy" className="underline text-navy">Privacy policy</a>.</li>
              <li><strong>Cloudflare R2</strong> — report file storage. <a href="https://www.cloudflare.com/privacypolicy/" className="underline text-navy">Privacy policy</a>.</li>
              <li><strong>Plausible Analytics</strong> — cookieless analytics. <a href="https://plausible.io/privacy" className="underline text-navy">Privacy policy</a>.</li>
              <li><strong>Sentry</strong> — error monitoring (PII-stripped). <a href="https://sentry.io/privacy/" className="underline text-navy">Privacy policy</a>.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">4. Data retention</h2>
            <p>Account and purchase data is retained for 7 years for accounting compliance. Lead opt-in data is retained until you unsubscribe. You may request deletion of your account at any time by emailing hello@maghrebinsights.co.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">5. Your rights</h2>
            <p>Under GDPR (if applicable) and Tunisian data protection law, you have the right to access, correct, or delete your personal data, and to object to processing. Contact hello@maghrebinsights.co to exercise these rights.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">6. Cookies</h2>
            <p>We use one functional cookie for authentication (Supabase session). No advertising or tracking cookies. Plausible Analytics is cookieless.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">7. Contact</h2>
            <p>Data controller: Maghreb Insights · hello@maghrebinsights.co</p>
          </section>
        </div>
      </div>
      <Footer />
    </>
  );
}
