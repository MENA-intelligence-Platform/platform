import type { MetadataRoute } from "next";
import { REPORTS } from "@/lib/catalog";

const BASE = "https://maghrebinsights.co";

export default function sitemap(): MetadataRoute.Sitemap {
  const reportEntries = REPORTS.map((r) => ({
    url: `${BASE}/reports/${r.slug}`,
    lastModified: new Date(),
    changeFrequency: "monthly" as const,
    priority: 0.8,
  }));

  return [
    { url: BASE, lastModified: new Date(), changeFrequency: "weekly", priority: 1 },
    { url: `${BASE}/reports`, lastModified: new Date(), changeFrequency: "weekly", priority: 0.9 },
    { url: `${BASE}/insights`, lastModified: new Date(), changeFrequency: "weekly", priority: 0.7 },
    ...reportEntries,
  ];
}
