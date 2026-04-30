import { describe, it, expect } from "vitest";
import { cn, formatUSD, slugify } from "@/lib/utils";

describe("cn", () => {
  it("merges class names", () => {
    expect(cn("foo", "bar")).toBe("foo bar");
  });

  it("handles conditional classes", () => {
    expect(cn("foo", false && "bar", "baz")).toBe("foo baz");
  });

  it("deduplicates tailwind classes", () => {
    expect(cn("p-4", "p-6")).toBe("p-6");
  });
});

describe("formatUSD", () => {
  it("formats whole dollars", () => {
    expect(formatUSD(79900)).toBe("$79,900");
  });

  it("formats zero", () => {
    expect(formatUSD(0)).toBe("$0");
  });

  it("formats large amounts", () => {
    expect(formatUSD(500000)).toBe("$500,000");
  });
});

describe("slugify", () => {
  it("lowercases and replaces spaces", () => {
    expect(slugify("Tunisia Consumer Spending")).toBe("tunisia-consumer-spending");
  });

  it("removes special characters", () => {
    expect(slugify("Report (2022)")).toBe("report-2022");
  });

  it("trims leading/trailing hyphens", () => {
    expect(slugify("  hello  ")).toBe("hello");
  });
});
