import type { Metadata } from "next";
import { NavBar } from "@/components/NavBar";
import { Footer } from "@/components/Footer";
import { ReportCard } from "@/components/ReportCard";
import { Badge } from "@/components/ui/badge";
import { COUNTRIES, SECTORS, filterReports } from "@/lib/catalog";
import Link from "next/link";
import { cn } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Reports Catalog",
  description:
    "Browse 50–80 page market intelligence reports for Tunisia, Morocco, Egypt, and Jordan. Filter by country and sector.",
};

interface PageProps {
  searchParams: { country?: string; sector?: string };
}

export default function ReportsPage({ searchParams }: PageProps) {
  const { country, sector } = searchParams;
  const reports = filterReports(country, sector);

  return (
    <>
      <NavBar />

      <div className="bg-navy py-14 text-white">
        <div className="mx-auto max-w-6xl px-4">
          <h1 className="text-3xl font-bold">Reports Catalog</h1>
          <p className="mt-2 text-white/70">
            {reports.length} report{reports.length !== 1 ? "s" : ""} available
            {country ? ` for ${country}` : ""}
            {sector ? ` in ${sector}` : ""}
          </p>
        </div>
      </div>

      <div className="mx-auto max-w-6xl px-4 py-10">
        {/* Filters */}
        <div className="mb-8 flex flex-wrap gap-3">
          <span className="text-sm font-medium text-muted-foreground self-center">Country:</span>
          <FilterLink label="All" href="/reports" active={!country} />
          {COUNTRIES.map((c) => (
            <FilterLink
              key={c}
              label={c}
              href={`/reports?country=${encodeURIComponent(c)}${sector ? `&sector=${encodeURIComponent(sector)}` : ""}`}
              active={country === c}
            />
          ))}

          <span className="ml-4 text-sm font-medium text-muted-foreground self-center">Sector:</span>
          <FilterLink
            label="All"
            href={`/reports${country ? `?country=${encodeURIComponent(country)}` : ""}`}
            active={!sector}
          />
          {SECTORS.map((s) => (
            <FilterLink
              key={s}
              label={s}
              href={`/reports?${country ? `country=${encodeURIComponent(country)}&` : ""}sector=${encodeURIComponent(s)}`}
              active={sector === s}
            />
          ))}
        </div>

        {reports.length === 0 ? (
          <div className="py-20 text-center text-muted-foreground">
            <p className="text-lg">No reports match these filters.</p>
            <Link href="/reports" className="mt-2 inline-block text-navy underline">
              Clear filters
            </Link>
          </div>
        ) : (
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {reports.map((r) => (
              <ReportCard key={r.slug} report={r} />
            ))}
          </div>
        )}
      </div>

      <Footer />
    </>
  );
}

function FilterLink({
  label,
  href,
  active,
}: {
  label: string;
  href: string;
  active: boolean;
}) {
  return (
    <Link href={href}>
      <Badge
        variant={active ? "default" : "outline"}
        className={cn("cursor-pointer text-sm px-3 py-1", active ? "" : "hover:border-navy")}
      >
        {label}
      </Badge>
    </Link>
  );
}
