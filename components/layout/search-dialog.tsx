"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { BookOpen, Code, LoaderCircle, Map as MapIcon, Search, Trophy } from "lucide-react";
import { apiFetch } from "@/lib/client-api";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import type { Difficulty } from "@/app/generated/prisma/enums";

type Results = {
  problems: { slug: string; title: string; difficulty: Difficulty; source: string; contest: { title: string } | null }[];
  topics: { slug: string; name: string }[];
  plans: { slug: string; name: string }[];
  contests: { slug: string; title: string; university: string | null; year: number | null }[];
};

type Row = { href: string; label: string; meta?: React.ReactNode; icon: typeof Code; group: string };

/** Global search, opened with Ctrl+K / Cmd+K or the header button. */
export function SearchDialog() {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [results, setResults] = useState<Results | null>(null);
  const [loading, setLoading] = useState(false);
  const [active, setActive] = useState(0);
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((o) => !o);
      }
    };
    const onOpen = () => setOpen(true);
    window.addEventListener("keydown", onKey);
    window.addEventListener("cf:open-search", onOpen);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("cf:open-search", onOpen);
    };
  }, []);

  useEffect(() => {
    if (open) setTimeout(() => inputRef.current?.focus(), 0);
  }, [open]);

  useEffect(() => {
    if (!q.trim()) return;
    const t = setTimeout(() => {
      setLoading(true);
      apiFetch<Results>(`/api/search?q=${encodeURIComponent(q.trim())}`)
        .then((r) => {
          setResults(r);
          setActive(0);
        })
        .catch(() => setResults(null))
        .finally(() => setLoading(false));
    }, 180);
    return () => clearTimeout(t);
  }, [q]);

  if (!open) return null;

  const shown = q.trim() ? results : null;
  const rows: Row[] = shown
    ? [
        ...shown.problems.map((p) => ({
          href: `/problems/${p.slug}`,
          label: p.title,
          meta: (
            <span className="flex items-center gap-3">
              {p.contest && <span className="text-xs text-ink-muted">{p.contest.title}</span>}
              <DifficultyBadge difficulty={p.difficulty} />
            </span>
          ),
          icon: Code,
          group: "Problems",
        })),
        ...shown.topics.map((t) => ({ href: `/roadmap/${t.slug}`, label: t.name, icon: MapIcon, group: "Topics" })),
        ...shown.plans.map((p) => ({ href: `/plans/${p.slug}`, label: p.name, icon: BookOpen, group: "Study plans" })),
        ...shown.contests.map((c) => ({
          href: `/contests/${c.slug}`,
          label: c.title,
          meta: <span className="text-xs text-ink-muted">{[c.university, c.year].filter(Boolean).join(" · ")}</span>,
          icon: Trophy,
          group: "Contests",
        })),
      ]
    : [];

  function go(row: Row | undefined) {
    if (!row) return;
    setOpen(false);
    setQ("");
    router.push(row.href);
  }

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/50 px-4 pt-[12vh]" onMouseDown={() => setOpen(false)}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Search"
        className="w-full max-w-xl overflow-hidden rounded-xl border border-line bg-surface shadow-2xl"
        onMouseDown={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-2 border-b border-line px-3">
          <Search className="size-4 text-ink-muted" aria-hidden />
          <input
            ref={inputRef}
            value={q}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Escape") setOpen(false);
              if (e.key === "ArrowDown") {
                e.preventDefault();
                setActive((a) => Math.min(a + 1, rows.length - 1));
              }
              if (e.key === "ArrowUp") {
                e.preventDefault();
                setActive((a) => Math.max(a - 1, 0));
              }
              if (e.key === "Enter") go(rows[active]);
            }}
            placeholder="Search problems, tags, topics, plans, contests…"
            aria-label="Search"
            className="h-12 flex-1 bg-transparent text-sm text-ink placeholder:text-ink-muted focus:outline-none"
          />
          {loading && <LoaderCircle className="size-4 animate-spin text-ink-muted" aria-hidden />}
          <kbd className="rounded border border-line px-1.5 text-[10px] text-ink-muted">Esc</kbd>
        </div>
        <div className="max-h-[50vh] overflow-y-auto p-1.5">
          {!q.trim() && <p className="px-3 py-6 text-center text-sm text-ink-muted">Type to search. Try “graph”, “dp” or a contest name.</p>}
          {shown && rows.length === 0 && (
            <p className="px-3 py-6 text-center text-sm text-ink-muted">No results for “{q.trim()}”.</p>
          )}
          {rows.map((row, i) => {
            const Icon = row.icon;
            const showGroup = i === 0 || rows[i - 1].group !== row.group;
            return (
              <div key={`${row.group}-${row.href}`}>
                {showGroup && <p className="px-2.5 pt-2 pb-1 text-[11px] font-medium tracking-wide text-ink-muted uppercase">{row.group}</p>}
                <button
                  type="button"
                  onMouseEnter={() => setActive(i)}
                  onClick={() => go(row)}
                  className={`flex w-full items-center gap-2.5 rounded-md px-2.5 py-2 text-left text-sm ${
                    i === active ? "bg-surface-2 text-ink" : "text-ink-2"
                  }`}
                >
                  <Icon className="size-4 shrink-0 text-ink-muted" aria-hidden />
                  <span className="min-w-0 flex-1 truncate">{row.label}</span>
                  {row.meta}
                </button>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export function SearchButton() {
  return (
    <button
      type="button"
      onClick={() => window.dispatchEvent(new Event("cf:open-search"))}
      className="flex h-8 items-center gap-2 rounded-md border border-line px-2.5 text-xs text-ink-muted transition-colors hover:border-line-strong hover:text-ink-2"
      aria-label="Search (Ctrl+K)"
    >
      <Search className="size-3.5" aria-hidden />
      <span className="hidden lg:inline">Search</span>
      <kbd className="hidden rounded border border-line px-1 text-[10px] lg:inline">Ctrl K</kbd>
    </button>
  );
}
