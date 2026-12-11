import { HeaderSkeleton, Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  return (
    <div className="mx-auto max-w-6xl space-y-10 px-4 py-8 sm:px-6" role="status" aria-label="Loading plans">
      <HeaderSkeleton />
      {[0, 1].map((s) => (
        <div key={s} className="space-y-3">
          <Skeleton className="h-4 w-28" />
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 3 }, (_, i) => <Skeleton key={i} className="h-52 rounded-xl" />)}
          </div>
        </div>
      ))}
    </div>
  );
}
