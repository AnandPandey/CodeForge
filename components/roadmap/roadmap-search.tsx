"use client";

import { useRouter } from "next/navigation";
import { Search } from "lucide-react";

export function RoadmapSearch({ defaultValue }: { defaultValue: string }) {
  const router = useRouter();
  return (
    <form
      role="search"
      onSubmit={(e) => {
        e.preventDefault();
        const q = String(new FormData(e.currentTarget).get("q") ?? "").trim();
        router.replace(q ? `/roadmap?q=${encodeURIComponent(q)}` : "/roadmap");
      }}
      className="relative"
    >
      <Search className="pointer-events-none absolute top-1/2 left-2.5 size-3.5 -translate-y-1/2 text-ink-muted" aria-hidden />
      <input
        name="q"
        defaultValue={defaultValue}
        placeholder="Filter topics"
        aria-label="Filter topics"
        className="h-9 w-56 rounded-md border border-line bg-surface pr-3 pl-8 text-sm text-ink placeholder:text-ink-muted focus:border-accent focus:outline-none"
      />
    </form>
  );
}
