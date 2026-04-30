import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { cookies } from "next/headers";
import { createClient } from "@/utils/supabase/server";
import { NavBar } from "@/components/NavBar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export const metadata: Metadata = { title: "Admin Panel" };

export default async function AdminPage() {
  const cookieStore = await cookies();
  const supabase = createClient(cookieStore);

  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) redirect("/login");

  // Check admin role claim — set via Supabase Dashboard: Auth → Users → edit user metadata
  // user_metadata.role = "admin"
  const isAdmin = (user.user_metadata as { role?: string })?.role === "admin";
  if (!isAdmin) redirect("/dashboard");

  return (
    <>
      <NavBar />
      <div className="mx-auto max-w-6xl px-4 py-12">
        <h1 className="text-2xl font-bold text-navy mb-2">Admin Panel</h1>
        <p className="text-muted-foreground mb-8 text-sm">
          Signed in as {user.email}
        </p>

        <div className="grid gap-6 md:grid-cols-3">
          {[
            { title: "Total Orders", value: "—" },
            { title: "Revenue (MTD)", value: "—" },
            { title: "Queue Jobs", value: "—" },
          ].map(({ title, value }) => (
            <Card key={title}>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">{title}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold text-navy">{value}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </>
  );
}
