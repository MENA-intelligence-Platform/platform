import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, CheckCircle, Download, FileText, Globe, Calendar, Lock } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { PriceTag } from "@/components/PriceTag";
import { SamplePreview } from "@/components/SamplePreview";
import { NavBar } from "@/components/NavBar";
import { Footer } from "@/components/Footer";
import { getReport, REPORTS } from "@/lib/catalog";

interface PageProps {
  params: { slug: string };
}

export async function generateStaticParams() {
  return REPORTS.map((r) => ({ slug: r.slug }));
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const report = getReport(params.slug);
  if (!report) return {};
  return {
    title: report.title,
    description: report.excerpt,
    openGraph: {
      title: report.title,
      description: report.excerpt,
      type: "website",
    },
  };
}

const WHAT_YOU_GET = [
  "Full PDF report (50–80 pages)",
  "Underlying CSV data files",
  "Commercial use license",
  "12 months of data updates",
  "Instant email delivery",
];

const COUNTRY_FLAG: Record<string, string> = {
  Tunisia: "🇹🇳",
  Morocco: "🇲🇦",
  Egypt: "🇪🇬",
  Jordan: "🇯🇴",
};

export default function ReportDetailPage({ params }: PageProps) {
  const report = getReport(params.slug);
  if (!report) notFound();

  const previewUrl = `/api/reports/${report.slug}/preview`;

  const structuredData = {
    "@context": "https://schema.org",
    "@type": "Product",
    name: report.title,
    description: report.excerpt,
    offers: {
      "@type": "Offer",
      price: (report.priceCents / 100).toFixed(2),
      priceCurrency: "USD",
      availability: "https://schema.org/InStock",
    },
  };

  return (
    <>
      <NavBar />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }}
      />

      <div className="mx-auto max-w-6xl px-4 py-8">
        <Link
          href="/reports"
          className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground mb-6"
        >
          <ArrowLeft className="h-4 w-4" /> Back to Reports
        </Link>

        <div className="grid gap-10 lg:grid-cols-3">
          {/* MAIN CONTENT */}
          <div className="lg:col-span-2 space-y-8">
            <div>
              <div className="flex flex-wrap gap-2 mb-3">
                <Badge variant="outline">
                  {COUNTRY_FLAG[report.country] ?? "🌍"} {report.country}
                </Badge>
                <Badge variant="muted">{report.sector}</Badge>
                {report.isNew && <Badge variant="gold">New</Badge>}
              </div>
              <h1 className="text-2xl font-bold text-navy sm:text-3xl">{report.title}</h1>
              <div className="mt-3 flex items-center gap-4 text-sm text-muted-foreground">
                <span className="flex items-center gap-1"><Calendar className="h-4 w-4" /> Survey year: {report.year}</span>
                <span className="flex items-center gap-1"><FileText className="h-4 w-4" /> {report.pages} pages</span>
                <span className="flex items-center gap-1"><Globe className="h-4 w-4" /> PDF + CSV data</span>
              </div>
            </div>

            <p className="text-muted-foreground leading-relaxed">{report.excerpt}</p>

            <div id="preview">
              <h2 className="text-lg font-semibold text-navy mb-4">Sample Preview</h2>
              <SamplePreview previewUrl={previewUrl} reportTitle={report.title} />
            </div>

            <div>
              <h2 className="text-lg font-semibold text-navy mb-3">Data Sources</h2>
              <div className="rounded-lg border bg-muted/30 p-4 text-sm text-muted-foreground space-y-2">
                <p>Primary source: World Bank Microdata Library (NADA API)</p>
                <p>National statistics agency cross-validation included</p>
                <p>Disclosure control applied: cells with n &lt; 30 observations suppressed</p>
                <p>Full source citations in report appendix</p>
              </div>
            </div>
          </div>

          {/* PURCHASE SIDEBAR */}
          <div className="lg:col-span-1">
            <Card className="sticky top-24">
              <CardContent className="pt-6 space-y-5">
                <PriceTag cents={report.priceCents} size="lg" />
                <Separator />

                <ul className="space-y-2">
                  {WHAT_YOU_GET.map((item) => (
                    <li key={item} className="flex items-start gap-2 text-sm">
                      <CheckCircle className="mt-0.5 h-4 w-4 shrink-0 text-gold" />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>

                <Separator />

                <form action="/api/checkout" method="POST">
                  <input type="hidden" name="slug" value={report.slug} />
                  <Button type="submit" size="lg" variant="gold" className="w-full">
                    <Download className="mr-2 h-4 w-4" />
                    Buy Now — ${(report.priceCents / 100).toFixed(0)}
                  </Button>
                </form>

                <div className="flex items-center justify-center gap-2 text-xs text-muted-foreground">
                  <Lock className="h-3 w-3" /> Secured by Stripe
                </div>

                <Separator />

                <div className="text-xs text-muted-foreground space-y-1">
                  <p>Need multiple reports? See our <Link href="/#pricing" className="underline text-navy">bundle pricing</Link>.</p>
                  <p>Enterprise or custom research? <a href="mailto:hello@maghrebinsights.co" className="underline text-navy">Contact us</a>.</p>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>

      <Footer />
    </>
  );
}
