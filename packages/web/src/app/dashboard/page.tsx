import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { cookies } from "next/headers";
import Link from "next/link";
import { Download, FileText, ArrowRight } from "lucide-react";
import { createClient } from "@/utils/supabase/server";
import { NavBar } from "@/components/NavBar";
import { Footer } from "@/components/Footer";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export const metadata: Metadata = { title: "Dashboard" };

export default async function DashboardPage() {
  const cookieStore = await cookies();
  const supabase = createClient(cookieStore);

  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    redirect("/login");
  }

  return (
    <>
      <NavBar />
      <div className="mx-auto max-w-6xl px-4 py-12">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-2xl font-bold text-navy">My Reports</h1>
          <p className="text-sm text-muted-foreground">{user.email}</p>
        </div>

        {/* Empty state — purchases come from the orders table via API */}
        <div className="py-20 text-center border rounded-xl bg-muted/30">
          <FileText className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
          <h2 className="text-lg font-semibold text-navy">No purchases yet</h2>
          <p className="mt-2 text-sm text-muted-foreground max-w-sm mx-auto">
            Your purchased reports will appear here with a download link valid for 12 months.
          </p>
          <Button className="mt-6" asChild>
            <Link href="/reports">
              Browse Reports <ArrowRight className="ml-2 h-4 w-4" />
            </Link>
          </Button>
        </div>

        {/* Example purchased card (design reference) */}
        <div className="mt-12">
          <h2 className="text-lg font-semibold text-navy mb-4 text-muted-foreground">
            Example — how a purchased report looks
          </h2>
          <Card className="max-w-md opacity-40 pointer-events-none select-none">
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <Badge variant="success">Purchased</Badge>
                <span className="text-xs text-muted-foreground">Expires 2027-04-30</span>
              </div>
              <CardTitle className="text-base mt-2">
                Tunisia Consumer Spending &amp; Household Budget Survey 2022
              </CardTitle>
            </CardHeader>
            <CardContent>
              <Button size="sm" className="gap-2">
                <Download className="h-4 w-4" /> Download PDF
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
      <Footer />
    </>
  );
}
