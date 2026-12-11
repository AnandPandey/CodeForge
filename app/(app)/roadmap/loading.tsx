import { HeaderSkeleton, Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  return (
    <div className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-6" role="status" aria-label="Loading roadmap">
      <HeaderSkeleton />
      {[3, 4, 3].map((n, s) => (
        <div key={s} className="space-y-2">
          <Skeleton className="h-3 w-16" />
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {Array.from({ length: n }, (_, i) => <Skeleton key={i} className="h-32 rounded-xl" />)}
          </div>
        </div>
      ))}
    </div>
  );
}
