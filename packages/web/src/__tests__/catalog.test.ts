import { describe, it, expect } from "vitest";
import { REPORTS, getReport, filterReports, COUNTRIES, SECTORS } from "@/lib/catalog";

describe("catalog", () => {
  it("has at least 6 reports", () => {
    expect(REPORTS.length).toBeGreaterThanOrEqual(6);
  });

  it("every report has required fields", () => {
    for (const r of REPORTS) {
      expect(r.slug).toBeTruthy();
      expect(r.title).toBeTruthy();
      expect(r.country).toBeTruthy();
      expect(r.sector).toBeTruthy();
      expect(r.priceCents).toBeGreaterThan(0);
      expect(r.pages).toBeGreaterThan(0);
      expect(r.excerpt).toBeTruthy();
    }
  });

  it("getReport returns correct report", () => {
    const r = getReport("tunisia-consumer-spending-2022");
    expect(r).toBeDefined();
    expect(r!.country).toBe("Tunisia");
    expect(r!.priceCents).toBe(79900);
  });

  it("getReport returns undefined for unknown slug", () => {
    expect(getReport("nonexistent-slug")).toBeUndefined();
  });

  it("filterReports by country", () => {
    const results = filterReports("Tunisia");
    expect(results.every((r) => r.country === "Tunisia")).toBe(true);
    expect(results.length).toBeGreaterThan(0);
  });

  it("filterReports by sector", () => {
    const results = filterReports(undefined, "Labor Market");
    expect(results.every((r) => r.sector === "Labor Market")).toBe(true);
  });

  it("filterReports by country and sector", () => {
    const results = filterReports("Tunisia", "Consumer Spending");
    expect(results.every((r) => r.country === "Tunisia" && r.sector === "Consumer Spending")).toBe(true);
  });

  it("COUNTRIES has no duplicates", () => {
    expect(new Set(COUNTRIES).size).toBe(COUNTRIES.length);
  });

  it("SECTORS has no duplicates", () => {
    expect(new Set(SECTORS).size).toBe(SECTORS.length);
  });
});
