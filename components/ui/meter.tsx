import { Progress } from "@/components/ui/progress";
import { cn } from "@/lib/utils";

/** Solved-of-total bar (shadcn Progress): one hue on a same-ramp track, the value stated in text beside it. */
export function Meter({ value, total, label, className = "" }: { value: number; total: number; label: string; className?: string }) {
  return <Progress aria-label={label} title={`${label}: ${value} of ${total} solved`} value={value} max={Math.max(total, 1)} className={cn(className)} />;
}
