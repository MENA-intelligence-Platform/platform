import { NextRequest, NextResponse } from "next/server";

export async function GET(
  _req: NextRequest,
  { params }: { params: { slug: string } }
) {
  const apiUrl = process.env.API_BASE_URL ?? "http://localhost:8000";
  const upstream = await fetch(`${apiUrl}/reports/${params.slug}/preview`, {
    headers: { Accept: "application/pdf" },
  });

  if (!upstream.ok) {
    return new NextResponse(null, { status: upstream.status });
  }

  const pdf = await upstream.arrayBuffer();
  return new NextResponse(pdf, {
    headers: {
      "Content-Type": "application/pdf",
      "Cache-Control": "public, max-age=3600",
    },
  });
}
