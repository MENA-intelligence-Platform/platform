import { NextRequest, NextResponse } from "next/server";
import Stripe from "stripe";
import { getReport } from "@/lib/catalog";

function getStripe() {
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) throw new Error("STRIPE_SECRET_KEY not configured");
  return new Stripe(key, { apiVersion: "2024-04-10" });
}

export async function POST(req: NextRequest) {
  try {
    const formData = await req.formData();
    const slug = formData.get("slug") as string | null;

    if (!slug) {
      return NextResponse.redirect(new URL("/reports", req.url));
    }

    const report = getReport(slug);
    if (!report) {
      return NextResponse.redirect(new URL("/reports", req.url));
    }

    const stripe = getStripe();
    const baseUrl = process.env.NEXT_PUBLIC_BASE_URL ?? `https://${req.headers.get("host")}`;

    const session = await stripe.checkout.sessions.create({
      mode: "payment",
      line_items: [
        {
          price_data: {
            currency: "usd",
            unit_amount: report.priceCents,
            product_data: {
              name: report.title,
              description: `${report.pages}-page market intelligence report`,
              metadata: { slug: report.slug },
            },
          },
          quantity: 1,
        },
      ],
      metadata: { slug: report.slug },
      success_url: `${baseUrl}/dashboard?purchase=success&slug=${report.slug}`,
      cancel_url: `${baseUrl}/reports/${report.slug}`,
    });

    return NextResponse.redirect(session.url!, { status: 303 });
  } catch (err) {
    console.error("Checkout error:", err);
    return NextResponse.json({ error: "Checkout failed" }, { status: 500 });
  }
}
