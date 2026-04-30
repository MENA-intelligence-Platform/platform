import type { Metadata } from "next";
import { NavBar } from "@/components/NavBar";
import { Footer } from "@/components/Footer";

export const metadata: Metadata = {
  title: "Methodology",
  description: "How Maghreb Insights builds its market intelligence reports from World Bank Microdata.",
};

export default function MethodologyPage() {
  return (
    <>
      <NavBar />
      <div className="mx-auto max-w-3xl px-4 py-16">
        <h1 className="text-3xl font-bold text-navy">Methodology</h1>
        <p className="mt-2 text-muted-foreground">
          How we build reports from raw microdata to publication-ready PDF.
        </p>

        <div className="mt-10 space-y-10 text-sm leading-relaxed text-foreground/80">

          <section>
            <h2 className="text-xl font-semibold text-navy mb-3">1. Data sources</h2>
            <p>All Maghreb Insights reports are built from primary microdata sources — the individual survey response files, not pre-aggregated tables:</p>
            <ul className="list-disc pl-5 space-y-2 mt-3">
              <li><strong>World Bank Microdata Library (NADA):</strong> Household Budget Surveys (HBS), Labour Force Surveys (LFS), and the Global Findex for all four countries.</li>
              <li><strong>Institut National de la Statistique (INS), Tunisia</strong></li>
              <li><strong>Haut-Commissariat au Plan (HCP), Morocco</strong></li>
              <li><strong>CAPMAS (Central Agency for Public Mobilization and Statistics), Egypt</strong></li>
              <li><strong>Department of Statistics (DoS), Jordan</strong></li>
            </ul>
            <p className="mt-3">Every report appendix lists the exact dataset ID, survey year, and access URL for each source used.</p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-navy mb-3">2. Indicator computation</h2>
            <p>Raw microdata files (SPSS .sav, Stata .dta, or CSV) are ingested via our open source data pipeline. Indicators are computed using probability weights provided by each survey, ensuring nationally representative estimates.</p>
            <p className="mt-3">Core computed indicators include:</p>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li>Income decile shares (weighted percentile method)</li>
              <li>Spending by category as share of total household expenditure</li>
              <li>Employment rate and labour force participation by gender × age group</li>
              <li>Banking access and mobile money usage rates</li>
              <li>Regional (governorate/prefecture) aggregates</li>
            </ul>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-navy mb-3">3. Disclosure control</h2>
            <p>To protect individual respondent privacy and ensure statistical reliability, we apply cell suppression: any aggregate cell with fewer than 30 underlying observations is replaced with &ldquo;&lt; suppressed &gt;&rdquo; in both the report tables and the underlying CSV data files.</p>
            <p className="mt-2">This threshold is consistent with international best practices for survey microdata publication (Eurostat, World Bank).</p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-navy mb-3">4. Narrative generation</h2>
            <p>Written analysis sections are generated using Anthropic&apos;s Claude model, given structured indicator outputs as input. All AI-generated text is reviewed against the underlying data for factual accuracy before publication. Prompts are deterministic and cached — regenerating the same report from the same data produces identical narrative text.</p>
          </section>

          <section>
            <h2 className="text-xl font-semibold text-navy mb-3">5. Reproducibility</h2>
            <p>Our report generator is open source (MIT license). Given the same input microdata, anyone can reproduce our outputs exactly. Chart rendering uses a fixed random seed and deterministic SVG IDs. PDF metadata timestamps are fixed at generation time.</p>
            <p className="mt-2">Source code: <a href="https://github.com/MENA-intelligence-Platform" className="underline text-navy" target="_blank" rel="noopener noreferrer">github.com/MENA-intelligence-Platform</a></p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-navy mb-2">6. Limitations</h2>
            <ul className="list-disc pl-5 space-y-1">
              <li>Survey data reflects the year of data collection, not the publication year.</li>
              <li>Self-reported income and expenditure data may be subject to recall bias.</li>
              <li>Sub-national granularity depends on the sample size of each survey — not all governorates are separately reportable for all indicators.</li>
              <li>Restricted-access datasets (where NADA registration is required) are noted in the source appendix.</li>
            </ul>
          </section>

        </div>
      </div>
      <Footer />
    </>
  );
}
