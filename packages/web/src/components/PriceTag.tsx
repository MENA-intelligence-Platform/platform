import { cn, formatUSD } from "@/lib/utils";

interface PriceTagProps {
  cents: number;
  originalCents?: number;
  period?: string;
  size?: "sm" | "md" | "lg";
  className?: string;
}

export function PriceTag({ cents, originalCents, period, size = "md", className }: PriceTagProps) {
  const sizes = {
    sm: { price: "text-2xl", period: "text-xs", original: "text-sm" },
    md: { price: "text-4xl", period: "text-sm", original: "text-base" },
    lg: { price: "text-5xl", period: "text-base", original: "text-lg" },
  };

  return (
    <div className={cn("flex flex-col", className)}>
      {originalCents && (
        <span className={cn("text-muted-foreground line-through", sizes[size].original)}>
          {formatUSD(originalCents)}
        </span>
      )}
      <div className="flex items-baseline gap-1">
        <span className={cn("font-bold text-navy", sizes[size].price)}>{formatUSD(cents)}</span>
        {period && (
          <span className={cn("text-muted-foreground", sizes[size].period)}>/{period}</span>
        )}
      </div>
    </div>
  );
}
