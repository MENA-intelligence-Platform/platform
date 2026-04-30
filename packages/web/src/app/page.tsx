import Link from "next/link";
import { ArrowRight, BarChart2, CheckCircle, FileText, Globe, Shield, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { PriceTag } from "@/components/PriceTag";
import { ReportCard } from "@/components/ReportCard";
import { NavBar } from "@/components/NavBar";
import { Footer } from "@/components/Footer";
import { REPORTS } from "@/lib/catalog";

const FEATURED = REPORTS.slice(0, 3);

const PROBLEMS = [
  {
    icon: Globe,
    title: "No reliable local data",
    body: "Consulting firms charge $40k+ for custom research that should cost $800. World Bank microdata is free but takes months to parse.",
  },
  {
    icon: BarChart2,
    title: "Reports that go stale instantly",
    body: "Static PDFs from 2019 circulate endlessly. Market intelligence needs to reflect the most recent survey cycles.",
  },
  {
    icon: Zap,
    title: "Entry reports block investment decisions",
    body: "Your team needs household spending, labor costs, and financial access data before committing to a market expansion.",
  },
];

const FEATURES = [
  "50–80 page PDF + raw CSV data files",
  "World Bank Microdata + national stats agencies",
  "Governorate / prefecture level breakdowns",
  "Income decile & demographic segments",
  "Disclosure-controlled (n≥30 cell suppression)",
  "12-month data freshness guarantee",
  "Instant delivery — download after purchase",
  "Commercial license for internal use",
];

const PRICING = [
  {
    name: "Single Report",
    priceCents: 79900,
    period: "one-time",
    description: "One country, one sector, one survey year.",
    features: [
      "Full PDF report (50–80 pages)",
      "Underlying CSV data",
      "Commercial use license",
      "12 months of updates",
    ],
    cta: "Browse Reports",
    href: "/reports",
    highlight: false,
  },
  {
    name: "Quarterly Bundle",
    priceCents: 240000,
    period: "quarter",
    description: "4 reports of your choice, refreshed each quarter.",
    features: [
      "4 reports per quarter",
      "Priority access to new releases",
      "All data files included",
      "Team license (up to 5 seats)",
      "Email support within 24 h",
    ],
    cta: "Start Bundle",
    href: "/reports#bundle",
    highlight: true,
    badge: "Most Popular",
  },
  {
    name: "Custom Research",
    priceCents: 500000,
    period: "project",
    description: "Bespoke analysis with your variables, custom segmentation.",
    features: [
      "Custom indicator set",
      "Methodology walk-through call",
      "Proprietary data integration",
      "Full source data handoff",
      "Dedicated analyst support",
    ],
    cta: "Contact Us",
    href: "mailto:hello@maghrebinsights.co",
    highlight: false,
  },
];

const FAQS = [
  {
    q: "Where does the data come from?",
    a: "We use the World Bank Microdata Library (NADA), national household budget surveys (HBS), labour force surveys (LFS), and the Global Findex. All sources are cited in the report appendix.",
  },
  {
    q: "Can I use the reports in client deliverables?",
    a: "Yes. Single and bundle purchases include a commercial license for internal business use and client presentations. You may not resell or redistribute the raw data files.",
  },
  {
    q: "How quickly are reports delivered?",
    a: "Instantly — you receive a download link by email and in your dashboard immediately after Stripe confirms payment.",
  },
  {
    q: "How fresh is the data?",
    a: "We track official survey release cycles and re-generate reports within 30 days of new microdata becoming available. Your purchase includes 12 months of updates at no additional cost.",
  },
  {
    q: "Do you cover countries outside the Maghreb?",
    a: "Currently Tunisia, Morocco, Egypt, and Jordan. Iraq, Saudi Arabia, and Lebanon are on the roadmap — sign up for the newsletter to be notified.",
  },
  {
    q: "Can I request a custom report?",
    a: "Absolutely. Contact hello@maghrebinsights.co with your requirements — sector, country, variable list, and timeline. Custom projects start at $5,000.",
  },
];

export default function HomePage() {
  return (
    <>
      <NavBar />

      {/* HERO */}
      <section className="relative overflow-hidden bg-navy py-24 text-white">
        <div className="absolute inset-0 opacity-5 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-gold to-transparent" />
        <div className="relative mx-auto max-w-6xl px-4 text-center">
          <Badge variant="gold" className="mb-6 text-sm px-4 py-1">
            MENA Market Intelligence · Powered by World Bank Microdata
          </Badge>
          <h1 className="text-4xl font-bold leading-tight tracking-tight sm:text-5xl lg:text-6xl">
            Stop guessing.
            <br />
            <span className="text-gold">Start with real data.</span>
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-white/70">
            50–80 page PDF market intelligence reports for Tunisia, Morocco, Egypt, and Jordan.
            Governorate-level breakdowns, income decile analysis, demographic segments — delivered
            instantly for $799.
          </p>
          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <Button size="xl" variant="gold" asChild>
              <Link href="/reports">
                Browse Reports <ArrowRight className="ml-2 h-5 w-5" />
              </Link>
            </Button>
            <Button size="xl" variant="outline" className="border-white text-white hover:bg-white hover:text-navy" asChild>
              <Link href="/reports/tunisia-consumer-spending-2022#preview">View Sample</Link>
            </Button>
          </div>
          <div className="mt-8 flex flex-wrap items-center justify-center gap-6 text-sm text-white/50">
            <span className="flex items-center gap-1.5"><CheckCircle className="h-4 w-4 text-gold" /> Instant download</span>
            <span className="flex items-center gap-1.5"><CheckCircle className="h-4 w-4 text-gold" /> Commercial license</span>
            <span className="flex items-center gap-1.5"><CheckCircle className="h-4 w-4 text-gold" /> 12-month data freshness</span>
          </div>
        </div>
      </section>

      {/* PROBLEM */}
      <section className="py-20 bg-muted/40">
        <div className="mx-auto max-w-6xl px-4">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-navy">The MENA data problem is real</h2>
            <p className="mt-3 text-muted-foreground">
              Entering a new market without reliable data costs more than any report.
            </p>
          </div>
          <div className="grid gap-6 md:grid-cols-3">
            {PROBLEMS.map(({ icon: Icon, title, body }) => (
              <Card key={title}>
                <CardContent className="pt-6">
                  <Icon className="h-8 w-8 text-gold mb-3" />
                  <h3 className="font-semibold text-navy mb-2">{title}</h3>
                  <p className="text-sm text-muted-foreground">{body}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* FEATURED REPORTS */}
      <section className="py-20">
        <div className="mx-auto max-w-6xl px-4">
          <div className="flex items-end justify-between mb-10">
            <div>
              <h2 className="text-3xl font-bold text-navy">Latest Reports</h2>
              <p className="mt-2 text-muted-foreground">
                Fresh microdata analysis across consumer, labor, and financial sectors.
              </p>
            </div>
            <Button variant="outline" asChild>
              <Link href="/reports">View all <ArrowRight className="ml-1 h-4 w-4" /></Link>
            </Button>
          </div>
          <div className="grid gap-6 md:grid-cols-3">
            {FEATURED.map((r) => (
              <ReportCard key={r.slug} report={r} />
            ))}
          </div>
        </div>
      </section>

      {/* WHAT'S INSIDE */}
      <section className="py-20 bg-navy text-white">
        <div className="mx-auto max-w-6xl px-4">
          <div className="grid gap-12 md:grid-cols-2 items-center">
            <div>
              <Badge variant="gold" className="mb-4">What's in every report</Badge>
              <h2 className="text-3xl font-bold mb-6">
                Institutional-grade analysis at a fraction of the price
              </h2>
              <ul className="space-y-3">
                {FEATURES.map((f) => (
                  <li key={f} className="flex items-start gap-2 text-white/80">
                    <CheckCircle className="mt-0.5 h-5 w-5 shrink-0 text-gold" />
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div className="rounded-xl border border-white/10 bg-white/5 p-6">
              <div className="flex items-center gap-3 mb-4">
                <FileText className="h-8 w-8 text-gold" />
                <div>
                  <p className="font-semibold">Tunisia Consumer Spending 2022</p>
                  <p className="text-sm text-white/50">Sample — Page 14 of 68</p>
                </div>
              </div>
              <div className="space-y-3 text-sm text-white/70">
                <div className="flex justify-between py-2 border-b border-white/10">
                  <span>Avg household food expenditure</span>
                  <span className="font-mono font-semibold text-white">TND 487/mo</span>
                </div>
                <div className="flex justify-between py-2 border-b border-white/10">
                  <span>Urban vs rural food share</span>
                  <span className="font-mono font-semibold text-white">34% vs 41%</span>
                </div>
                <div className="flex justify-between py-2 border-b border-white/10">
                  <span>Bottom decile food share</span>
                  <span className="font-mono font-semibold text-white">52%</span>
                </div>
                <div className="flex justify-between py-2">
                  <span>Tunis governorate premium</span>
                  <span className="font-mono font-semibold text-gold">+18% vs national</span>
                </div>
              </div>
              <Button variant="gold" size="sm" className="mt-4 w-full" asChild>
                <Link href="/reports/tunisia-consumer-spending-2022">Get Full Report — $799</Link>
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* PRICING */}
      <section id="pricing" className="py-20">
        <div className="mx-auto max-w-6xl px-4">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-navy">Simple, transparent pricing</h2>
            <p className="mt-3 text-muted-foreground">No subscriptions by default. Pay per report or bundle.</p>
          </div>
          <div className="grid gap-6 md:grid-cols-3">
            {PRICING.map((tier) => (
              <Card
                key={tier.name}
                className={tier.highlight ? "border-navy ring-2 ring-navy shadow-lg" : ""}
              >
                <CardContent className="pt-6">
                  {tier.badge && <Badge variant="default" className="mb-3">{tier.badge}</Badge>}
                  <h3 className="text-xl font-bold text-navy">{tier.name}</h3>
                  <p className="mt-1 text-sm text-muted-foreground">{tier.description}</p>
                  <PriceTag cents={tier.priceCents} period={tier.period} size="md" className="my-5" />
                  <Separator className="mb-5" />
                  <ul className="space-y-2">
                    {tier.features.map((f) => (
                      <li key={f} className="flex items-start gap-2 text-sm">
                        <CheckCircle className="mt-0.5 h-4 w-4 shrink-0 text-gold" />
                        <span>{f}</span>
                      </li>
                    ))}
                  </ul>
                  <Button
                    variant={tier.highlight ? "default" : "outline"}
                    className="mt-6 w-full"
                    asChild
                  >
                    <Link href={tier.href}>{tier.cta}</Link>
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* TRUST BAND */}
      <section className="border-y bg-muted/30 py-10">
        <div className="mx-auto max-w-6xl px-4">
          <div className="flex flex-wrap items-center justify-center gap-8 text-sm text-muted-foreground">
            <div className="flex items-center gap-2">
              <Shield className="h-5 w-5 text-navy" />
              <span>Stripe-secured payments</span>
            </div>
            <div className="flex items-center gap-2">
              <Globe className="h-5 w-5 text-navy" />
              <span>World Bank Microdata Library</span>
            </div>
            <div className="flex items-center gap-2">
              <FileText className="h-5 w-5 text-navy" />
              <span>National statistics agencies</span>
            </div>
            <div className="flex items-center gap-2">
              <Zap className="h-5 w-5 text-navy" />
              <span>Instant PDF delivery</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle className="h-5 w-5 text-navy" />
              <span>Commercial license included</span>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section className="py-20">
        <div className="mx-auto max-w-3xl px-4">
          <h2 className="text-3xl font-bold text-navy text-center mb-10">
            Frequently asked questions
          </h2>
          <div className="space-y-6">
            {FAQS.map(({ q, a }) => (
              <div key={q} className="border-b pb-6">
                <h3 className="font-semibold text-navy mb-2">{q}</h3>
                <p className="text-muted-foreground text-sm">{a}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA BANNER */}
      <section className="py-16 bg-gold">
        <div className="mx-auto max-w-6xl px-4 text-center">
          <h2 className="text-3xl font-bold text-navy">Ready to enter your next market?</h2>
          <p className="mt-3 text-navy/70">
            Download a market intelligence report today. Instant delivery, 12-month updates.
          </p>
          <Button size="xl" variant="default" className="mt-8" asChild>
            <Link href="/reports">
              Browse All Reports <ArrowRight className="ml-2 h-5 w-5" />
            </Link>
          </Button>
        </div>
      </section>

      <Footer />
    </>
  );
}
