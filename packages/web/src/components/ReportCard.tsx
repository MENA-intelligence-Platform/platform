import Link from "next/link";
import { FileText, Calendar, Globe } from "lucide-react";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PriceTag } from "@/components/PriceTag";

export interface ReportMeta {
  slug: string;
  title: string;
  country: string;
  sector: string;
  year: number;
  pages: number;
  priceCents: number;
  excerpt: string;
  isNew?: boolean;
}

interface ReportCardProps {
  report: ReportMeta;
}

const COUNTRY_FLAG: Record<string, string> = {
  Tunisia: "🇹🇳",
  Morocco: "🇲🇦",
  Egypt: "🇪🇬",
  Jordan: "🇯🇴",
};

export function ReportCard({ report }: ReportCardProps) {
  return (
    <Card className="flex flex-col hover:shadow-md transition-shadow">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between gap-2">
          <div className="flex flex-wrap gap-1.5">
            <Badge variant="outline">
              {COUNTRY_FLAG[report.country] ?? "🌍"} {report.country}
            </Badge>
            <Badge variant="muted">{report.sector}</Badge>
            {report.isNew && <Badge variant="gold">New</Badge>}
          </div>
        </div>
        <CardTitle className="mt-2 text-base leading-snug">{report.title}</CardTitle>
      </CardHeader>

      <CardContent className="flex-1 text-sm text-muted-foreground">
        <p className="line-clamp-3">{report.excerpt}</p>
        <div className="mt-3 flex items-center gap-4 text-xs">
          <span className="flex items-center gap-1">
            <Calendar className="h-3 w-3" /> {report.year}
          </span>
          <span className="flex items-center gap-1">
            <FileText className="h-3 w-3" /> {report.pages} pages
          </span>
          <span className="flex items-center gap-1">
            <Globe className="h-3 w-3" /> PDF + Data
          </span>
        </div>
      </CardContent>

      <CardFooter className="flex items-center justify-between pt-4 border-t">
        <PriceTag cents={report.priceCents} size="sm" />
        <div className="flex gap-2">
          <Button variant="outline" size="sm" asChild>
            <Link href={`/reports/${report.slug}#preview`}>Preview</Link>
          </Button>
          <Button size="sm" asChild>
            <Link href={`/reports/${report.slug}`}>Buy Now</Link>
          </Button>
        </div>
      </CardFooter>
    </Card>
  );
}
