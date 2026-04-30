import type { Metadata } from "next";
import { NavBar } from "@/components/NavBar";
import { Footer } from "@/components/Footer";

export const metadata: Metadata = {
  title: "Insights",
  description: "Free analysis and commentary on MENA markets from the Maghreb Insights team.",
};

export default function InsightsPage() {
  return (
    <>
      <NavBar />
      <div className="mx-auto max-w-6xl px-4 py-16">
        <div className="max-w-2xl">
          <h1 className="text-3xl font-bold text-navy">Insights</h1>
          <p className="mt-3 text-muted-foreground">
            Free analysis on MENA consumer trends, labor markets, and financial inclusion. Sign up
            for the newsletter to get new posts by email.
          </p>
        </div>

        <div className="mt-16 py-20 text-center border rounded-xl bg-muted/30 max-w-lg mx-auto">
          <p className="text-lg font-semibold text-navy">First post coming soon</p>
          <p className="mt-2 text-sm text-muted-foreground">
            Subscribe via the footer to be notified when we publish.
          </p>
        </div>
      </div>
      <Footer />
    </>
  );
}
