import { cn } from "@/lib/utils";

/** Placeholder block for loading states. Pulses unless the user prefers reduced motion. */
export function Skeleton({ className, ...props }: React.ComponentProps<"div">) {
  return <div aria-hidden className={cn("rounded-md bg-surface-2 motion-safe:animate-pulse", className)} {...props} />;
}

/** Page title + description placeholder shared by the loading states. */
export function HeaderSkeleton() {
  return (
    <div className="space-y-2">
      <Skeleton className="h-7 w-56" />
      <Skeleton className="h-4 w-full max-w-xl" />
    </div>
  );
}
