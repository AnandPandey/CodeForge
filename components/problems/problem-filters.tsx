"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { Search, X } from "lucide-react";
import { NativeSelect } from "@/components/ui/input";


export function ProblemFilters({ topics, lists, companies, signedIn }: { topics: { slug: string; name: string }[]; lists: { slug: string; name: string }[]; companies: { slug: string; name: string }[]; signedIn: boolean }) {
  const router = useRouter();
  const pathname = usePathname();
  const params = useSearchParams();
  const [q, setQ] = useState(params.get("q") ?? "");

  function update(key: string, value: string) {
    const next = new URLSearchParams(params.toString());
    if (value) next.set(key, value);
    else next.delete(key);
    next.delete("page");
    router.replace(`${pathname}?${next.toString()}`);
  }

  useEffect(() => {
    const t = setTimeout(() => {
      if ((params.get("q") ?? "") !== q) update("q", q.trim());
    }, 300);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q]);

  const active = ["q", "difficulty", "topic", "list", "company", "judged", "status", "source", "bookmarked", "sort"].some((k) => params.get(k));
  return (
    <div className="flex flex-wrap items-center gap-2">
      <div className="relative min-w-52 flex-1">
        <Search className="pointer-events-none absolute top-1/2 left-2.5 size-3.5 -translate-y-1/2 text-ink-muted" aria-hidden />
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search by title or tag"
          aria-label="Search problems"
          className="h-9 w-full rounded-md border border-line bg-surface pr-3 pl-8 text-sm text-ink placeholder:text-ink-muted focus:border-accent focus:outline-none"
        />
      </div>
      <NativeSelect aria-label="Topic" className="w-auto" value={params.get("topic") ?? ""} onChange={(e) => update("topic", e.target.value)}>
        <option value="">All topics</option>
        {topics.map((t) => <option key={t.slug} value={t.slug}>{t.name}</option>)}
      </NativeSelect>
      <NativeSelect aria-label="List" className="w-auto" value={params.get("list") ?? ""} onChange={(e) => update("list", e.target.value)}>
        <option value="">Any list</option>
        {lists.map((l) => <option key={l.slug} value={l.slug}>{l.name}</option>)}
      </NativeSelect>
      {companies.length > 0 && (
        <NativeSelect aria-label="Company" className="w-auto" value={params.get("company") ?? ""} onChange={(e) => update("company", e.target.value)}>
          <option value="">Any company</option>
          {companies.map((c) => <option key={c.slug} value={c.slug}>{c.name}</option>)}
        </NativeSelect>
      )}
      <NativeSelect aria-label="Judging" className="w-auto" value={params.get("judged") ?? ""} onChange={(e) => update("judged", e.target.value)}>
        <option value="">Judged and link-out</option>
        <option value="true">Judged on CodeForge</option>
        <option value="false">Link-out only</option>
      </NativeSelect>
      <NativeSelect aria-label="Difficulty" className="w-auto" value={params.get("difficulty") ?? ""} onChange={(e) => update("difficulty", e.target.value)}>
        <option value="">Any difficulty</option>
        <option value="EASY">Easy</option>
        <option value="MEDIUM">Medium</option>
        <option value="HARD">Hard</option>
      </NativeSelect>
      <NativeSelect aria-label="Source" className="w-auto" value={params.get("source") ?? ""} onChange={(e) => update("source", e.target.value)}>
        <option value="">All sources</option>
        <option value="CURATED">CodeForge curated</option>
        <option value="CUSTOM">Imported / custom</option>
        {signedIn && <option value="MINE">Created by me</option>}
      </NativeSelect>
      {signedIn && (
        <>
          <NativeSelect aria-label="Status" className="w-auto" value={params.get("status") ?? ""} onChange={(e) => update("status", e.target.value)}>
            <option value="">Any status</option>
            <option value="solved">Solved</option>
            <option value="attempted">Attempted, unsolved</option>
            <option value="unattempted">Not attempted</option>
          </NativeSelect>
          <NativeSelect aria-label="Bookmarked" className="w-auto" value={params.get("bookmarked") ?? ""} onChange={(e) => update("bookmarked", e.target.value)}>
            <option value="">All</option>
            <option value="true">Bookmarked</option>
          </NativeSelect>
        </>
      )}
      <NativeSelect aria-label="Sort" className="w-auto" value={params.get("sort") ?? ""} onChange={(e) => update("sort", e.target.value)}>
        <option value="">Roadmap order</option>
        <option value="title">Title</option>
        <option value="difficulty">Difficulty</option>
        <option value="newest">Newest</option>
      </NativeSelect>
      {active && (
        <button type="button" onClick={() => { setQ(""); router.replace(pathname); }} className="inline-flex h-9 items-center gap-1 rounded-md px-2 text-xs text-ink-muted hover:text-ink">
          <X className="size-3.5" aria-hidden /> Clear
        </button>
      )}
    </div>
  );
}
