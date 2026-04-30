import Link from "next/link";
import { Button } from "@/components/ui/button";

export function NavBar() {
  return (
    <header className="sticky top-0 z-50 w-full border-b bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4">
        <Link href="/" className="flex items-center gap-2">
          <span className="text-xl font-bold text-navy">Maghreb</span>
          <span className="rounded bg-gold px-1.5 py-0.5 text-xs font-bold text-navy">
            INSIGHTS
          </span>
        </Link>

        <nav className="hidden items-center gap-6 text-sm font-medium md:flex">
          <Link href="/reports" className="text-foreground/70 hover:text-foreground transition-colors">
            Reports
          </Link>
          <Link href="/insights" className="text-foreground/70 hover:text-foreground transition-colors">
            Insights
          </Link>
          <Link href="/#pricing" className="text-foreground/70 hover:text-foreground transition-colors">
            Pricing
          </Link>
        </nav>

        <div className="flex items-center gap-3">
          <Button variant="ghost" size="sm" asChild>
            <Link href="/login">Sign in</Link>
          </Button>
          <Button size="sm" asChild>
            <Link href="/reports">Browse Reports</Link>
          </Button>
        </div>
      </div>
    </header>
  );
}
