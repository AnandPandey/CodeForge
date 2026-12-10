import Link from "next/link";
import { CircleCheck, Lock, Sparkles } from "lucide-react";
import { getCurrentUser } from "@/lib/auth";
import { getRoadmap } from "@/lib/topics";
import { Meter } from "@/components/ui/meter";
import { PageHeader } from "@/components/layout/page-header";
import { RoadmapSearch } from "@/components/roadmap/roadmap-search";

export const metadata = { title: "DSA Roadmap" };

/** Groups topics into tiers by prerequisite depth, so the page reads top-down like a roadmap. */
function tiers<T extends { slug: string; prerequisites: string[] }>(topics: T[]) {
  const depth = new Map<string, number>();
  const bySlug = new Map(topics.map((t) => [t.slug, t]));
  const d = (slug: string): number => {
    if (depth.has(slug)) return depth.get(slug)!;
    const t = bySlug.get(slug);
    const v = !t || t.prerequisites.length === 0 ? 0 : 1 + Math.max(...t.prerequisites.map(d));
    depth.set(slug, v);
    return v;
  };
  const out: T[][] = [];
  for (const t of topics) (out[d(t.slug)] ??= []).push(t);
  return out.filter(Boolean);
}

export default async function RoadmapPage({ searchParams }: { searchParams: Promise<{ q?: string }> }) {
  const user = await getCurrentUser();
  const { q } = await searchParams;
  const { topics, recommended } = await getRoadmap(user);
  const query = q?.trim().toLowerCase() ?? "";
  const shown = query ? topics.filter((t) => t.name.toLowerCase().includes(query) || t.description.toLowerCase().includes(query)) : topics;
  const names = new Map(topics.map((t) => [t.slug, t.name]));

  return (
    <div className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-6">
      <PageHeader
        title="DSA Roadmap"
        description="Seventeen topics in a sensible learning order. Each card opens its problem collection; prerequisites suggest what to learn first."
        actions={<RoadmapSearch defaultValue={q ?? ""} />}
      />

      {user && recommended.length > 0 && !query && (
        <div className="flex flex-wrap items-center gap-2 rounded-xl border border-line bg-surface px-4 py-3 text-sm">
          <Sparkles className="size-4 text-accent" aria-hidden />
          <span className="text-ink-2">Recommended next:</span>
          {recommended.map((slug) => (
            <Link key={slug} href={`/roadmap/${slug}`} className="rounded-md bg-surface-2 px-2 py-1 text-ink hover:bg-line">
              {names.get(slug)}
            </Link>
          ))}
        </div>
      )}

      {shown.length === 0 && <p className="text-sm text-ink-muted">No topics match “{q}”.</p>}

      <ol className="space-y-6">
        {tiers(shown).map((tier, i) => (
          <li key={i}>
            <p className="mb-2 text-xs font-medium tracking-wide text-ink-muted uppercase">Stage {i + 1}</p>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {tier.map((t) => (
                <Link
                  key={t.slug}
                  href={`/roadmap/${t.slug}`}
                  className={`group flex flex-col gap-3 rounded-xl border bg-surface p-4 transition-colors hover:border-line-strong ${
                    recommended.includes(t.slug) && user ? "border-accent/50" : "border-line"
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <h2 className="font-medium text-ink group-hover:text-accent">{t.name}</h2>
                    {t.complete ? (
                      <CircleCheck className="size-4 shrink-0 text-good" aria-label="Complete" />
                    ) : !t.unlocked && user ? (
                      <span title="Prerequisites not started yet"><Lock className="size-3.5 shrink-0 text-ink-muted" aria-label="Prerequisites not started" /></span>
                    ) : null}
                  </div>
                  <p className="line-clamp-2 text-xs leading-relaxed text-ink-muted">{t.description}</p>
                  <div className="mt-auto space-y-2">
                    <div className="flex items-center justify-between text-xs text-ink-muted">
                      <span>
                        <span className="text-easy">{t.difficulty.EASY}E</span> · <span className="text-medium">{t.difficulty.MEDIUM}M</span> ·{" "}
                        <span className="text-hard">{t.difficulty.HARD}H</span>
                      </span>
                      <span className="tabular-nums">{t.solved}/{t.total} solved</span>
                    </div>
                    <Meter value={t.solved} total={t.total} label={`${t.name} completion`} />
                    {t.prerequisites.length > 0 && (
                      <p className="text-[11px] text-ink-muted">After: {t.prerequisites.map((p) => names.get(p)).join(", ")}</p>
                    )}
                  </div>
                </Link>
              ))}
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}
