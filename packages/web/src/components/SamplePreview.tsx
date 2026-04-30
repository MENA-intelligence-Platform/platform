"use client";

import { useState } from "react";
import { FileText, Loader2, Lock } from "lucide-react";
import { Button } from "@/components/ui/button";

interface SamplePreviewProps {
  previewUrl: string;
  reportTitle: string;
}

export function SamplePreview({ previewUrl, reportTitle }: SamplePreviewProps) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  return (
    <div className="relative w-full overflow-hidden rounded-xl border bg-muted">
      {/* Watermark overlay on bottom half */}
      <div className="pointer-events-none absolute bottom-0 left-0 right-0 z-10 flex h-2/5 flex-col items-center justify-end bg-gradient-to-t from-white via-white/80 to-transparent pb-6">
        <div className="flex items-center gap-2 rounded-full border border-navy/20 bg-white/90 px-4 py-2 text-sm font-medium text-navy shadow-sm">
          <Lock className="h-4 w-4 text-gold" />
          Sample — purchase for full report
        </div>
      </div>

      {loading && !error && (
        <div className="absolute inset-0 flex items-center justify-center bg-muted">
          <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
        </div>
      )}

      {error ? (
        <div className="flex h-64 flex-col items-center justify-center gap-3 text-muted-foreground">
          <FileText className="h-12 w-12" />
          <p className="text-sm">Preview unavailable</p>
          <Button variant="outline" size="sm" asChild>
            <a href={previewUrl} target="_blank" rel="noopener noreferrer">
              Open PDF
            </a>
          </Button>
        </div>
      ) : (
        <iframe
          src={`${previewUrl}#toolbar=0&navpanes=0&scrollbar=0`}
          title={`Sample preview of ${reportTitle}`}
          className="h-[600px] w-full"
          onLoad={() => setLoading(false)}
          onError={() => { setLoading(false); setError(true); }}
        />
      )}
    </div>
  );
}
