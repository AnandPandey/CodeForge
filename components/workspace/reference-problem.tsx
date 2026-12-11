import Link from "next/link";
import { ExternalLink, Info } from "lucide-react";
import type { ProblemDetail } from "@/lib/problems";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import { StatusBadge } from "@/components/ui/status-badge";
import { Markdown } from "@/components/markdown";
import { BookmarkButton } from "@/components/problems/bookmark-button";
import { SelfReportButton } from "@/components/problems/self-report-button";
import { NotesPanel } from "./notes-panel";

/**
 * Page for a catalog problem CodeForge has no tests for: nothing can be run
 * or judged, so there is no editor. It links to the original, tracks
 * self-reported progress, and keeps notes and bookmarks.
 */
export function ReferenceProblem({ problem, signedIn, note }: { problem: ProblemDetail; signedIn: boolean; note: string }) {
  const solved = Boolean(problem.state?.solved);
  return (
    <div className="mx-auto grid max-w-6xl gap-8 px-4 py-8 sm:px-6 lg:grid-cols-5">
      <article className="space-y-5 lg:col-span-3">
        <header className="space-y-3">
          <div className="flex items-start justify-between gap-3">
            <h1 className="text-2xl font-semibold tracking-tight">{problem.title}</h1>
            {signedIn && <BookmarkButton problemId={problem.id} initial={problem.bookmarked} size="md" />}
          </div>
          <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-xs text-ink-muted">
            <DifficultyBadge difficulty={problem.difficulty} />
            {solved && <StatusBadge status="ACCEPTED" />}
            {problem.state?.selfReported && <span>self-reported</span>}
          </div>
          <div className="flex flex-wrap gap-1">
            {problem.topics.map((t) => <Link key={t.slug} href={`/roadmap/${t.slug}`} className="rounded bg-surface-2 px-1.5 py-0.5 text-xs text-ink-2 hover:text-ink">{t.name}</Link>)}
            {problem.lists.map((l) => <Link key={l.slug} href={`/plans/${l.slug}`} className="rounded border border-line px-1.5 py-0.5 text-xs text-ink-muted hover:text-ink">{l.name}</Link>)}
            {problem.companies.map((c) => <Link key={c.slug} href={`/problems?company=${c.slug}`} className="rounded border border-line px-1.5 py-0.5 text-xs text-ink-muted hover:text-ink">{c.name}</Link>)}
          </div>
        </header>
        <div className="flex gap-2.5 rounded-lg border border-line bg-surface p-4 text-sm text-ink-2">
          <Info className="mt-0.5 size-4 shrink-0 text-accent" aria-hidden />
          <div className="space-y-2">
            <Markdown highlight>{problem.statement}</Markdown>
            <div className="flex flex-wrap gap-3 pt-1">
              {problem.externalUrl && (
                <a href={problem.externalUrl} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1.5 rounded-md bg-accent px-3 py-1.5 text-sm font-medium text-white hover:bg-accent-strong">
                  <ExternalLink className="size-4" aria-hidden /> Open the original problem
                </a>
              )}
              {problem.altUrl && (
                <a href={problem.altUrl} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1.5 rounded-md border border-line-strong px-3 py-1.5 text-sm text-ink hover:border-ink-muted">
                  <ExternalLink className="size-4" aria-hidden /> Free alternative (LintCode)
                </a>
              )}
            </div>
          </div>
        </div>
        {signedIn ? (
          <SelfReportButton problemId={problem.id} initial={Boolean(problem.state?.selfReported)} />
        ) : (
          <p className="text-sm text-ink-muted"><Link href={`/login?next=/problems/${problem.slug}`} className="text-accent hover:underline">Log in</Link> to track progress.</p>
        )}
        {problem.attribution && <p className="border-t border-line pt-4 text-xs text-ink-muted">{problem.attribution}</p>}
      </article>
      <aside className="rounded-xl border border-line bg-surface lg:col-span-2">
        <h2 className="border-b border-line px-4 py-3 text-sm font-medium">Notes</h2>
        <NotesPanel problemId={problem.id} initial={note} signedIn={signedIn} />
      </aside>
    </div>
  );
}
