import Link from "next/link";
import { Plus } from "lucide-react";
import { prisma } from "@/lib/prisma";
import { requireAdminPage } from "@/lib/auth";
import { judgeHealth } from "@/lib/judge/client";
import { PageHeader } from "@/components/layout/page-header";
import { Panel } from "@/components/ui/panel";
import { ButtonLink } from "@/components/ui/form";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import { CollectionImport, CompanyImport, DatasetImport, TopicManager } from "@/components/admin/admin-tools";

export const metadata = { title: "Admin" };

export default async function AdminPage() {
  await requireAdminPage("/admin");
  const [counts, curated, topics, publicContests, plans, judge] = await Promise.all([
    Promise.all([
      prisma.user.count(),
      prisma.problem.count({ where: { source: "CURATED" } }),
      prisma.problem.count({ where: { source: "CUSTOM" } }),
      prisma.testCase.count({ where: { isSample: false } }),
      prisma.submission.count(),
      prisma.contest.count(),
    ]),
    prisma.problem.findMany({
      where: { source: "CURATED", testCases: { some: {} } },
      orderBy: { order: "asc" },
      select: { id: true, slug: true, title: true, difficulty: true, referenceCode: true, _count: { select: { testCases: true } } },
    }),
    prisma.topic.findMany({ orderBy: { order: "asc" }, include: { _count: { select: { problems: true } } } }),
    prisma.contest.findMany({ where: { visibility: "PUBLIC" }, orderBy: { createdAt: "desc" }, include: { owner: { select: { email: true } }, _count: { select: { problems: true } } } }),
    prisma.collection.findMany({ orderBy: [{ kind: "asc" }, { order: "asc" }], include: { _count: { select: { problems: true } } } }),
    judgeHealth(),
  ]);
  const [users, curatedCount, customCount, hiddenTests, submissions, contests] = counts;
  const stat = (label: string, v: number | string) => (
    <div className="rounded-xl border border-line bg-surface p-4"><p className="text-xs text-ink-muted">{label}</p><p className="mt-1 text-xl font-semibold tabular-nums">{v}</p></div>
  );
  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader title="Admin" description="Manage curated content, topics, plans and public archives." actions={<ButtonLink href="/problems/new"><Plus className="size-4" aria-hidden />New problem</ButtonLink>} />
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4 lg:grid-cols-7">
        {stat("Users", users)}
        {stat("Curated problems", curatedCount)}
        {stat("Custom problems", customCount)}
        {stat("Hidden tests", hiddenTests)}
        {stat("Submissions", submissions)}
        {stat("Contests", contests)}
        {stat("Judge", judge.ok ? `up (${(judge as { free?: number }).free ?? "?"} free)` : "down")}
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <Panel title={`Curated problems (${curated.length})`}>
          <ul className="max-h-[32rem] divide-y divide-line overflow-y-auto">
            {curated.map((p) => (
              <li key={p.id} className="flex items-center gap-3 px-4 py-2 text-sm">
                <Link href={`/problems/${p.slug}/edit`} className="min-w-0 flex-1 truncate text-ink hover:text-accent">{p.title}</Link>
                <span className="text-xs text-ink-muted">{p._count.testCases} tests{p.referenceCode ? " · ref" : ""}</span>
                <DifficultyBadge difficulty={p.difficulty} />
              </li>
            ))}
          </ul>
        </Panel>
        <div className="space-y-6">
          <Panel title="Import JSON problem dataset"><div className="p-4"><DatasetImport /></div></Panel>
          <Panel title="Company tags"><div className="p-4"><CompanyImport /></div></Panel>
          <Panel title={`Lists & plans (${plans.length})`}>
            <ul className="divide-y divide-line">
              {plans.map((p) => (
                <li key={p.id} className="flex items-center justify-between px-4 py-2 text-sm">
                  <Link href={`/plans/${p.slug}`} className="text-ink hover:text-accent">{p.name}</Link>
                  <span className="text-xs text-ink-muted">{p._count.problems} problems · {p.kind.toLowerCase()} · {p.ownerId ? "user" : "platform"}</span>
                </li>
              ))}
            </ul>
            <div className="border-t border-line p-4"><CollectionImport /></div>
          </Panel>
        </div>
      </div>
      <Panel title="Roadmap topics"><div className="p-4"><TopicManager topics={topics} /></div></Panel>
      <Panel title={`Public contest archives (${publicContests.length})`}>
        {publicContests.length === 0 ? (
          <p className="p-4 text-sm text-ink-muted">No public contests.</p>
        ) : (
          <ul className="divide-y divide-line">
            {publicContests.map((c) => (
              <li key={c.id} className="flex items-center gap-3 px-4 py-2 text-sm">
                <Link href={`/contests/${c.slug}`} className="text-ink hover:text-accent">{c.title}</Link>
                <span className="text-xs text-ink-muted">{c._count.problems} problems · {c.owner?.email ?? "platform"}</span>
                <Link href={`/contests/${c.slug}/edit`} className="ml-auto text-xs text-ink-muted hover:text-ink">Edit</Link>
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  );
}
