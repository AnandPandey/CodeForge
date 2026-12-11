import { Skeleton } from "@/components/ui/skeleton";

/** Two-pane placeholder (statement + editor) shown instantly while a problem loads. */
export default function Loading() {
  return (
    <div className="grid h-[calc(100dvh-3.5rem)] gap-px bg-line md:grid-cols-[42%_1fr]" role="status" aria-label="Loading problem">
      <div className="space-y-4 bg-canvas p-5">
        <Skeleton className="h-6 w-2/3" />
        <div className="flex gap-2"><Skeleton className="h-5 w-16 rounded-full" /><Skeleton className="h-5 w-24 rounded-full" /></div>
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-11/12" />
        <Skeleton className="h-4 w-4/5" />
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-24 w-full" />
      </div>
      <div className="hidden flex-col gap-px md:flex">
        <Skeleton className="h-10 w-full rounded-none" />
        <Skeleton className="flex-1 rounded-none bg-editor" />
        <Skeleton className="h-40 w-full rounded-none" />
      </div>
    </div>
  );
}
