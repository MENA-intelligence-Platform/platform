import type { ReportMeta } from "@/components/ReportCard";

export const REPORTS: ReportMeta[] = [
  {
    slug: "tunisia-consumer-spending-2022",
    title: "Tunisia Consumer Spending & Household Budget Survey 2022",
    country: "Tunisia",
    sector: "Consumer Spending",
    year: 2022,
    pages: 68,
    priceCents: 79900,
    isNew: true,
    excerpt:
      "Comprehensive analysis of household expenditure patterns across Tunisia's 24 governorates. Covers food, housing, transport, healthcare, and discretionary spending by income decile, region, and household type.",
  },
  {
    slug: "tunisia-labor-market-2023",
    title: "Tunisia Labor Market & Employment Outlook 2023",
    country: "Tunisia",
    sector: "Labor Market",
    year: 2023,
    pages: 72,
    priceCents: 79900,
    excerpt:
      "Labor force participation, employment rates, and wage structures from Tunisia's national LFS. Includes youth unemployment deep-dive, gender employment gaps, and formal vs. informal sector breakdown.",
  },
  {
    slug: "tunisia-digital-financial-inclusion-2023",
    title: "Tunisia Digital & Financial Inclusion Index 2023",
    country: "Tunisia",
    sector: "Financial Services",
    year: 2023,
    pages: 61,
    priceCents: 79900,
    excerpt:
      "Banking penetration, mobile money adoption, and digital payment usage across Tunisia. Findex microdata reveals the 40% of adults still unbanked and where fintech opportunity is highest.",
  },
  {
    slug: "morocco-consumer-spending-2022",
    title: "Morocco Household Consumption Survey 2022",
    country: "Morocco",
    sector: "Consumer Spending",
    year: 2022,
    pages: 74,
    priceCents: 79900,
    excerpt:
      "HCP National Living Conditions Survey microdata analysis. Urban/rural splits, regional variation across 12 prefectures, income quintile expenditure patterns, and consumer price sensitivity indices.",
  },
  {
    slug: "egypt-labor-market-2023",
    title: "Egypt Labor Force Survey — Quarterly Trends 2023",
    country: "Egypt",
    sector: "Labor Market",
    year: 2023,
    pages: 78,
    priceCents: 79900,
    excerpt:
      "CAPMAS ELFS microdata covering Egypt's 27 governorates. Employment by sector, private/public split, informal employment rates, and working-hours distribution across urban/rural divides.",
  },
  {
    slug: "jordan-financial-inclusion-2022",
    title: "Jordan Financial Inclusion & Digital Payments 2022",
    country: "Jordan",
    sector: "Financial Services",
    year: 2022,
    pages: 58,
    priceCents: 79900,
    excerpt:
      "CBJ and Findex data on Jordan's rapidly evolving digital payments landscape. eFAWATEERcom adoption, mobile wallet growth, SME financing gaps, and refugee-population financial access.",
  },
];

export function getReport(slug: string): ReportMeta | undefined {
  return REPORTS.find((r) => r.slug === slug);
}

export function filterReports(country?: string, sector?: string): ReportMeta[] {
  return REPORTS.filter((r) => {
    if (country && r.country !== country) return false;
    if (sector && r.sector !== sector) return false;
    return true;
  });
}

export const COUNTRIES = [...new Set(REPORTS.map((r) => r.country))];
export const SECTORS = [...new Set(REPORTS.map((r) => r.sector))];
