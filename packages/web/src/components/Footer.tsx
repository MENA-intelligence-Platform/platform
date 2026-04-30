"use client";

import Link from "next/link";
import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

export function Footer() {
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState<"idle" | "loading" | "done" | "error">("idle");

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setStatus("loading");
    try {
      const res = await fetch("/api/leads", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, source: "footer" }),
      });
      setStatus(res.ok ? "done" : "error");
    } catch {
      setStatus("error");
    }
  }

  return (
    <footer className="border-t bg-navy text-white">
      <div className="mx-auto max-w-6xl px-4 py-16">
        <div className="grid gap-12 md:grid-cols-4">
          <div className="md:col-span-2">
            <div className="flex items-center gap-2">
              <span className="text-xl font-bold">Maghreb</span>
              <span className="rounded bg-gold px-1.5 py-0.5 text-xs font-bold text-navy">
                INSIGHTS
              </span>
            </div>
            <p className="mt-3 text-sm text-white/70 max-w-sm">
              Professional market intelligence for Tunisia, Morocco, Egypt, and Jordan. Powered by
              World Bank Microdata and national statistics agencies.
            </p>

            <form onSubmit={handleSubmit} className="mt-6 flex gap-2 max-w-sm">
              <Input
                type="email"
                placeholder="Your email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="bg-white/10 border-white/20 text-white placeholder:text-white/50 focus-visible:ring-gold"
              />
              <Button type="submit" variant="gold" disabled={status === "loading" || status === "done"}>
                {status === "done" ? "✓" : "Notify me"}
              </Button>
            </form>
            {status === "done" && (
              <p className="mt-2 text-xs text-gold">You're on the list. We'll send new reports your way.</p>
            )}
          </div>

          <div>
            <h4 className="text-sm font-semibold uppercase tracking-wider text-white/50">Reports</h4>
            <ul className="mt-4 space-y-2 text-sm text-white/70">
              <li><Link href="/reports?country=Tunisia" className="hover:text-white transition-colors">Tunisia</Link></li>
              <li><Link href="/reports?country=Morocco" className="hover:text-white transition-colors">Morocco</Link></li>
              <li><Link href="/reports?country=Egypt" className="hover:text-white transition-colors">Egypt</Link></li>
              <li><Link href="/reports?country=Jordan" className="hover:text-white transition-colors">Jordan</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-semibold uppercase tracking-wider text-white/50">Company</h4>
            <ul className="mt-4 space-y-2 text-sm text-white/70">
              <li><Link href="/insights" className="hover:text-white transition-colors">Insights Blog</Link></li>
              <li><Link href="/methodology" className="hover:text-white transition-colors">Methodology</Link></li>
              <li><Link href="/privacy" className="hover:text-white transition-colors">Privacy Policy</Link></li>
              <li><Link href="/terms" className="hover:text-white transition-colors">Terms of Service</Link></li>
              <li>
                <a href="mailto:hello@maghrebinsights.co" className="hover:text-white transition-colors">
                  hello@maghrebinsights.co
                </a>
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-12 border-t border-white/10 pt-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-white/40">
          <p>© {new Date().getFullYear()} Maghreb Insights. All rights reserved.</p>
          <p>
            Data sourced from{" "}
            <a href="https://microdata.worldbank.org" target="_blank" rel="noopener noreferrer" className="hover:text-white/70 underline">
              World Bank Microdata Library
            </a>{" "}
            and national statistics agencies.
          </p>
        </div>
      </div>
    </footer>
  );
}
