import { HeaderSkeleton, Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  return (
    <div className="mx-auto max-w-7xl space-y-5 px-4 py-8 sm:px-6" role="status" aria-label="Loading problems">
      <HeaderSkeleton />
      <div className="flex flex-wrap gap-2">
        {Array.from({ length: 5 }, (_, i) => <Skeleton key={i} className="h-9 w-32" />)}
      </div>
      <div className="divide-y divide-line rounded-xl border border-line bg-surface">
        {Array.from({ length: 12 }, (_, i) => (
          <div key={i} className="flex items-center gap-3 px-4 py-3">
            <Skeleton className="size-4 rounded-full" />
            <Skeleton className="h-4 flex-1" />
            <Skeleton className="hidden h-4 w-24 sm:block" />
            <Skeleton className="h-5 w-16 rounded-full" />
          </div>
        ))}
      </div>
    </div>
  );
}
