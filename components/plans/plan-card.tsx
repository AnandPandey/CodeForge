import Link from "next/link";
import { ArrowUpRight, Clock, Hourglass, Layers } from "lucide-react";
import type { listCollections } from "@/lib/collections";
import { estimateMinutes, formatMinutes, LEVEL_TONE, planMeta } from "@/lib/plan-info";
import { Meter } from "@/components/ui/meter";

type Col = Awaited<ReturnType<typeof listCollections>>[number];

const HUES = ["hue-0", "hue-1", "hue-2", "hue-3", "hue-4", "hue-5"];

/** One card for a list or a study plan: level, time frame, difficulty mix, size, progress. */
export function PlanCard({ c, index, signedIn }: { c: Col; index: number; signedIn: boolean }) {
  const meta = planMeta(c.slug);
  const empty = c.total === 0;
  const mix = c.byDifficulty;
  const mins = estimateMinutes(mix);
  const hue = HUES[index % HUES.length];
  return (
    <Link href={`/plans/${c.slug}`} className={`${hue} tone-bar card-glow group flex h-full flex-col gap-3 rounded-xl border border-line bg-surface p-5`}>
      <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-medium">
        <span className="tone-chip rounded-full px-2 py-0.5">{c.kind === "PLAN" ? "Study plan" : "List"}</span>
        {meta && <span className={`tone-${LEVEL_TONE[meta.level]} tone-chip rounded-full px-2 py-0.5`}>{meta.level}</span>}
        {meta && (
          <span className="inline-flex items-center gap-1 rounded-full bg-surface-2 px-2 py-0.5 text-ink-2">
            <Clock className="size-3" aria-hidden />{meta.duration}
          </span>
        )}
        <ArrowUpRight className="ml-auto size-4 text-ink-muted opacity-0 transition-opacity group-hover:opacity-100" aria-hidden />
      </div>
      <div className="space-y-1">
        <h3 className="font-medium text-ink">{c.name}</h3>
        <p className="line-clamp-3 text-sm text-ink-muted">{meta?.audience ?? c.description}</p>
      </div>
      <div className="mt-auto space-y-2.5">
        {!empty && (
          <>
            <div className="flex h-1.5 overflow-hidden rounded-full bg-surface-2" role="img" aria-label={mix.map((d) => `${d.total} ${d.difficulty.toLowerCase()}`).join(", ")}>
              {mix.filter((d) => d.total > 0).map((d) => (
                <span key={d.difficulty} style={{ width: `${(d.total / c.total) * 100}%` }} className={d.difficulty === "EASY" ? "bg-easy" : d.difficulty === "MEDIUM" ? "bg-medium" : "bg-hard"} />
              ))}
            </div>
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs">
              {mix.map((d) => (
                <span key={d.difficulty} className={d.difficulty === "EASY" ? "text-easy" : d.difficulty === "MEDIUM" ? "text-medium" : "text-hard"}>
                  {d.total} {d.difficulty[0] + d.difficulty.slice(1).toLowerCase()}
                </span>
              ))}
            </div>
          </>
        )}
        <div className="flex items-center justify-between text-xs text-ink-muted">
          <span className="inline-flex items-center gap-1"><Layers className="size-3.5" aria-hidden />{empty ? "not imported" : `${c.total} problems`}</span>
          {!empty && <span className="inline-flex items-center gap-1"><Hourglass className="size-3.5" aria-hidden />{formatMinutes(mins)}</span>}
          {signedIn && !empty && <span className="tabular-nums text-ink-2">{c.done}/{c.total} solved</span>}
        </div>
        {signedIn && !empty && <Meter value={c.done} total={c.total} label={`${c.name} progress`} />}
      </div>
    </Link>
  );
}
