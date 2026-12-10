import { prisma } from "@/lib/prisma";
import { notFound } from "next/navigation";
import { Download, ExternalLink, FileUp, Lock, Pencil, Play, Plus } from "lucide-react";
import { getCurrentUser } from "@/lib/auth";
import { getContest } from "@/lib/contests";
import { contestPhase } from "@/lib/dates";
import { formatDate } from "@/lib/format";
import { PageHeader } from "@/components/layout/page-header";
import { ButtonLink } from "@/components/ui/form";
import { Panel } from "@/components/ui/panel";
import { Meter } from "@/components/ui/meter";
import { ContestPhaseBadge } from "@/components/contests/contest-phase";
import { ProblemTable } from "@/components/problems/problem-table";
import { Markdown } from "@/components/markdown";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const p = await params;
  const r = await prisma.contest.findUnique({ where: { slug: p.slug }, select: { title: true, visibility: true } });
  return { title: r?.visibility === "PUBLIC" ? r.title : "Contest" };
}

export default async function ContestPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const user = await getCurrentUser();
  const contest = await getContest(user, slug);
  if (!contest) notFound();
  const phase = contestPhase(contest.startTime, contest.endTime, contest.loadedAt.getTime());
  const next = contest.problems.find((p) => !p.state?.solved);
  const meta = [contest.university, contest.year, contest.round].filter(Boolean).join(" · ");
  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        back={{ href: "/contests", label: "Contest Archive" }}
        title={
          <span className="inline-flex items-center gap-2">
            {contest.title}
            {contest.visibility === "PRIVATE" && <Lock className="size-4 text-ink-muted" aria-label="Private" />}
          </span>
        }
        description={
          <span className="flex flex-wrap items-center gap-x-3 gap-y-1">
            {meta && <span>{meta}</span>}
            <ContestPhaseBadge phase={phase} />
            {contest.startTime && <span>{formatDate(contest.startTime)}{contest.endTime ? ` – ${formatDate(contest.endTime)}` : ""}</span>}
            {contest.owner?.name && <span>by {contest.owner.name}</span>}
            {contest.url && <a href={contest.url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 hover:text-ink"><ExternalLink className="size-3.5" aria-hidden />Original</a>}
          </span>
        }
        actions={
          <>
            {next && user && <ButtonLink href={`/problems/${next.slug}`}><Play className="size-4" aria-hidden />{contest.solvedCount ? "Continue" : "Start"}</ButtonLink>}
            {contest.canEdit && (
              <>
                <ButtonLink variant="secondary" href={`/import?contest=${contest.id}`}><FileUp className="size-4" aria-hidden />Import HTML</ButtonLink>
                <ButtonLink variant="ghost" href={`/problems/new?contest=${contest.id}`}><Plus className="size-4" aria-hidden />Problem</ButtonLink>
                <ButtonLink variant="ghost" href={`/api/contests/${contest.id}/export`}><Download className="size-4" aria-hidden />Export</ButtonLink>
                <ButtonLink variant="ghost" href={`/contests/${contest.slug}/edit`}><Pencil className="size-4" aria-hidden />Edit</ButtonLink>
              </>
            )}
          </>
        }
      />
      {user && contest.problems.length > 0 && (
        <div className="max-w-sm space-y-1.5">
          <p className="text-sm text-ink-2">{contest.solvedCount} of {contest.problems.length} solved</p>
          <Meter value={contest.solvedCount} total={contest.problems.length} label="Contest completion" />
        </div>
      )}
      {contest.description && <Markdown>{contest.description}</Markdown>}
      <Panel title="Problems">
        <ProblemTable
          problems={contest.problems}
          filtered={false}
          showBookmark={Boolean(user)}
          emptyAction={contest.canEdit ? <p>Use <strong>Import HTML</strong> to add problems from saved contest pages.</p> : undefined}
        />
      </Panel>
    </div>
  );
}
