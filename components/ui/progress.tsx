"use client";

import * as React from "react";
import { Progress as ProgressPrimitive } from "radix-ui";
import { cn } from "@/lib/utils";

export function Progress({ className, value, max = 100, ...props }: React.ComponentProps<typeof ProgressPrimitive.Root>) {
  const pct = max ? Math.min(100, Math.max(0, ((value ?? 0) / max) * 100)) : 0;
  return (
    <ProgressPrimitive.Root data-slot="progress" value={value} max={max} className={cn("relative h-1.5 w-full overflow-hidden rounded-full bg-accent-track", className)} {...props}>
      <ProgressPrimitive.Indicator data-slot="progress-indicator" className="h-full rounded-full bg-accent transition-all" style={{ width: `${pct}%` }} />
    </ProgressPrimitive.Root>
  );
}
