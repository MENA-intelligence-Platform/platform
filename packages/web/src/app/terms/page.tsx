import type { Metadata } from "next";
import { NavBar } from "@/components/NavBar";
import { Footer } from "@/components/Footer";

export const metadata: Metadata = {
  title: "Terms of Service",
  robots: { index: true, follow: true },
};

export default function TermsPage() {
  return (
    <>
      <NavBar />
      <div className="mx-auto max-w-3xl px-4 py-16">
        <h1 className="text-3xl font-bold text-navy">Terms of Service</h1>
        <p className="mt-2 text-sm text-muted-foreground">Last updated: April 30, 2026</p>

        <div className="mt-8 prose prose-slate max-w-none space-y-8 text-sm leading-relaxed text-foreground/80">

          <section>
            <h2 className="text-lg font-semibold text-navy">1. Acceptance</h2>
            <p>By purchasing or downloading any report from Maghreb Insights (&ldquo;we,&rdquo; &ldquo;us,&rdquo; or &ldquo;our&rdquo;) at maghrebinsights.co (the &ldquo;Service&rdquo;), you agree to these Terms of Service. If you do not agree, do not use the Service.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">2. License to Use Reports</h2>
            <p>Each report purchase grants you a non-exclusive, non-transferable license to:</p>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li>Use the report for internal business purposes.</li>
              <li>Include excerpts (up to 20% of any report) in client-facing presentations with attribution to &ldquo;Maghreb Insights (maghrebinsights.co).&rdquo;</li>
              <li>Use the underlying CSV data files for modelling and analysis.</li>
            </ul>
            <p className="mt-3">You may <strong>not</strong>:</p>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li>Redistribute, resell, or sublicense the report or data files.</li>
              <li>Publish the full report or data files publicly.</li>
              <li>Remove copyright notices or attribution.</li>
            </ul>
            <p className="mt-3">Quarterly bundle licenses cover up to 5 named users within a single legal entity. Enterprise licenses are available on request.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">3. Payment and Refunds</h2>
            <p>All payments are processed by Stripe. Prices are in USD. Because reports are digital goods delivered immediately upon payment, we do not offer refunds after download unless the report is materially defective (e.g., corrupt file, wrong country/year on cover). Refund requests must be submitted within 7 days of purchase to hello@maghrebinsights.co.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">4. Data Accuracy</h2>
            <p>Reports are derived from publicly available survey microdata. We apply statistical best practices including weighted aggregation and disclosure control (cell suppression for n &lt; 30). However, we make no warranty that the data is error-free or suitable for any particular purpose. You are responsible for validating outputs before making business decisions.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">5. Subscriptions</h2>
            <p>Quarterly subscriptions are billed every 90 days via Stripe. You may cancel at any time from your dashboard; cancellation takes effect at the end of the current billing period. No partial refunds are issued for unused credits within a billing period.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">6. Intellectual Property</h2>
            <p>All report content, visualisations, and analyses are proprietary and protected by copyright. The underlying platform engine is MIT-licensed open source; the reports are not. See our <a href="https://github.com/MENA-intelligence-Platform" className="underline text-navy">GitHub repository</a> for the open source components.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">7. Limitation of Liability</h2>
            <p>To the maximum extent permitted by law, Maghreb Insights shall not be liable for any indirect, incidental, or consequential damages arising from your use of our reports. Our total liability for any claim shall not exceed the amount you paid for the report in question.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">8. Governing Law</h2>
            <p>These Terms are governed by the laws of Tunisia. Disputes shall be resolved in the courts of Tunis, Tunisia.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy">9. Contact</h2>
            <p>Questions about these Terms: <a href="mailto:hello@maghrebinsights.co" className="underline text-navy">hello@maghrebinsights.co</a></p>
          </section>
        </div>
      </div>
      <Footer />
    </>
  );
}
