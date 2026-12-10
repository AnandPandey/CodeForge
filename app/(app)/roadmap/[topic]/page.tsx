import Link from "next/link";
import { notFound } from "next/navigation";
import { prisma } from "@/lib/prisma";
import { getCurrentUser } from "@/lib/auth";
import { listProblems } from "@/lib/problems";
import { PageHeader } from "@/components/layout/page-header";
import { Meter } from "@/components/ui/meter";
import { Panel } from "@/components/ui/panel";
import { ProblemTable } from "@/components/problems/problem-table";

export async function generateMetadata({ params }: { params: Promise<{ topic: string }> }) {
  const p = await params;
  const r = await prisma.topic.findUnique({ where: { slug: p.topic }, select: { name: true } });
  return { title: r?.name ?? "Not found" };
}

export default async function TopicPage({ params }: { params: Promise<{ topic: string }> }) {
  const { topic: slug } = await params;
  const user = await getCurrentUser();
  const topic = await prisma.topic.findUnique({ where: { slug } });
  if (!topic) notFound();
  const [{ problems }, prereqs, next] = await Promise.all([
    listProblems(user, { topic: slug, pageSize: 200 }),
    prisma.topic.findMany({ where: { slug: { in: topic.prerequisites } }, select: { slug: true, name: true } }),
    prisma.topic.findMany({ where: { prerequisites: { has: slug } }, select: { slug: true, name: true } }),
  ]);
  const solved = problems.filter((p) => p.state?.solved).length;
  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader back={{ href: "/roadmap", label: "Roadmap" }} title={topic.name} description={topic.description} />
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-line bg-surface p-4 sm:col-span-1">
          <p className="text-xs text-ink-muted">Progress</p>
          <p className="mt-1 text-2xl font-semibold tabular-nums">{solved} / {problems.length}</p>
          <Meter className="mt-3" value={solved} total={problems.length} label={`${topic.name} completion`} />
        </div>
        <div className="rounded-xl border border-line bg-surface p-4 text-sm">
          <p className="text-xs text-ink-muted">Learn first</p>
          <div className="mt-2 flex flex-wrap gap-1.5">
            {prereqs.length ? prereqs.map((t) => <Link key={t.slug} href={`/roadmap/${t.slug}`} className="rounded bg-surface-2 px-2 py-1 text-xs text-ink-2 hover:text-ink">{t.name}</Link>) : <span className="text-ink-muted">Nothing — a starting point.</span>}
          </div>
        </div>
        <div className="rounded-xl border border-line bg-surface p-4 text-sm">
          <p className="text-xs text-ink-muted">Unlocks</p>
          <div className="mt-2 flex flex-wrap gap-1.5">
            {next.length ? next.map((t) => <Link key={t.slug} href={`/roadmap/${t.slug}`} className="rounded bg-surface-2 px-2 py-1 text-xs text-ink-2 hover:text-ink">{t.name}</Link>) : <span className="text-ink-muted">—</span>}
          </div>
        </div>
      </div>
      <Panel title={`${problems.length} problems`}>
        <ProblemTable problems={problems} filtered={false} showBookmark={Boolean(user)} />
      </Panel>
    </div>
  );
}
