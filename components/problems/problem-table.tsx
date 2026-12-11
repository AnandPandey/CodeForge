import Link from "next/link";
import { Circle, CircleCheck, CircleDot, ExternalLink, ListChecks, Lock } from "lucide-react";
import type { ProblemSummary } from "@/lib/problems";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import { EmptyState } from "@/components/ui/empty-state";
import { BookmarkButton } from "./bookmark-button";

function SolveState({ state }: { state: ProblemSummary["state"] }) {
  if (state?.solved) return <CircleCheck className="size-4 text-good" aria-label="Solved" />;
  if (state && state.attempts > 0) return <CircleDot className="size-4 text-ink-2" aria-label="Attempted" />;
  return <Circle className="size-4 text-line-strong" aria-label="Not attempted" />;
}

export function SourceLabel({ p }: { p: Pick<ProblemSummary, "source" | "contest" | "visibility" | "isDraft"> }) {
  if (p.source === "CURATED") return <span className="text-xs text-ink-muted">CodeForge</span>;
  return (
    <span className="inline-flex items-center gap-1 text-xs text-ink-muted">
      {p.visibility === "PRIVATE" && <Lock className="size-3" aria-label="Private" />}
      {p.contest ? (
        <Link href={`/contests/${p.contest.slug}`} className="hover:text-ink-2">{p.contest.title}</Link>
      ) : (
        "Imported"
      )}
      {p.isDraft && <span className="rounded bg-surface-2 px-1 text-[10px]">draft</span>}
    </span>
  );
}

export function ProblemTable({
  problems,
  filtered,
  showBookmark = false,
  emptyAction,
}: {
  problems: ProblemSummary[];
  filtered: boolean;
  showBookmark?: boolean;
  emptyAction?: React.ReactNode;
}) {
  if (problems.length === 0) {
    return (
      <EmptyState icon={ListChecks} title={filtered ? "No problems match these filters" : "No problems here yet"}>
        {emptyAction}
      </EmptyState>
    );
  }
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="text-xs text-ink-muted">
          <tr className="border-b border-line">
            <th className="w-10 px-4 py-2 font-normal"><span className="sr-only">Status</span></th>
            <th className="py-2 pr-4 font-normal">Title</th>
            <th className="hidden py-2 pr-4 font-normal lg:table-cell">Topics</th>
            <th className="hidden py-2 pr-4 font-normal md:table-cell">Source</th>
            <th className="py-2 pr-4 font-normal">Difficulty</th>
            {showBookmark && <th className="w-12 py-2 pr-3 font-normal"><span className="sr-only">Bookmark</span></th>}
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {problems.map((p) => (
            <tr key={p.id} className="transition-colors hover:bg-surface-2/60">
              <td className="px-4 py-2.5"><SolveState state={p.state} /></td>
              <td className="py-2.5 pr-4">
                <Link href={`/problems/${p.slug}`} className="font-medium text-ink hover:text-accent">
                  {p.label && <span className="mr-1.5 text-ink-muted">{p.label}.</span>}
                  {p.title}
                </Link>
                {p.source === "CUSTOM" && p.judged && p.hiddenTestCount === 0 && (
                  <span className="ml-2 text-[11px] text-warning" title="Only sample tests are configured">samples only</span>
                )}
                {!p.judged && (
                  <span className="ml-2 inline-flex items-center gap-1 text-[11px] text-ink-muted" title="No tests on CodeForge: opens the original problem">
                    <ExternalLink className="size-3" aria-hidden />link
                  </span>
                )}
              </td>
              <td className="hidden py-2.5 pr-4 lg:table-cell">
                <div className="flex flex-wrap gap-1">
                  {p.topics.map((t) => (
                    <Link key={t.slug} href={`/roadmap/${t.slug}`} className="rounded bg-surface-2 px-1.5 py-0.5 text-xs text-ink-2 hover:text-ink">
                      {t.name}
                    </Link>
                  ))}
                  {p.topics.length === 0 && p.tags.slice(0, 3).map((t) => (
                    <span key={t} className="rounded bg-surface-2 px-1.5 py-0.5 text-xs text-ink-muted">{t}</span>
                  ))}
                </div>
              </td>
              <td className="hidden py-2.5 pr-4 md:table-cell"><SourceLabel p={p} /></td>
              <td className="py-2.5 pr-4"><span className="inline-flex items-center gap-1"><DifficultyBadge difficulty={p.difficulty} />{p.difficultyEstimated && <span className="text-[10px] text-ink-muted" title="Difficulty is CodeForge's estimate">est.</span>}</span></td>
              {showBookmark && (
                <td className="py-1 pr-3"><BookmarkButton problemId={p.id} initial={p.bookmarked} /></td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
