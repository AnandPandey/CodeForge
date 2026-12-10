import Link from "next/link";
import { History } from "lucide-react";
import { prisma } from "@/lib/prisma";
import { requireUserPage } from "@/lib/auth";
import { LANGUAGE_LABELS } from "@/constants/languages";
import { PageHeader } from "@/components/layout/page-header";
import { Panel } from "@/components/ui/panel";
import { EmptyState } from "@/components/ui/empty-state";
import { StatusBadge } from "@/components/ui/status-badge";
import { Pagination } from "@/components/ui/pagination";

export const metadata = { title: "Submissions" };
const PAGE = 50;

export default async function SubmissionsPage({ searchParams }: { searchParams: Promise<{ page?: string; kind?: string }> }) {
  const user = await requireUserPage("/submissions");
  const sp = await searchParams;
  const page = Math.max(1, Number(sp.page) || 1);
  const kind: "RUN" | "SUBMIT" | undefined = sp.kind === "RUN" ? "RUN" : sp.kind === "ALL" ? undefined : "SUBMIT";
  const where = { userId: user.id, ...(kind ? { kind } : {}) };
  const [total, rows] = await Promise.all([
    prisma.submission.count({ where }),
    prisma.submission.findMany({
      where,
      orderBy: { createdAt: "desc" },
      skip: (page - 1) * PAGE,
      take: PAGE,
      select: { id: true, kind: true, status: true, language: true, passedCount: true, totalCount: true, timeMs: true, memoryKb: true, createdAt: true, problem: { select: { slug: true, title: true } } },
    }),
  ]);
  const tab = (k: string, label: string) => (
    <Link href={`/submissions?kind=${k}`} className={`rounded-md px-3 py-1.5 text-sm ${(sp.kind ?? "SUBMIT") === k ? "bg-surface-2 text-ink" : "text-ink-muted hover:text-ink"}`}>{label}</Link>
  );
  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader title="Submissions" description={`${total} ${kind === "RUN" ? "runs" : kind ? "submissions" : "runs and submissions"}`} />
      <div className="flex gap-1">{tab("SUBMIT", "Submissions")}{tab("RUN", "Runs")}{tab("ALL", "All")}</div>
      <Panel>
        {rows.length === 0 ? (
          <EmptyState icon={History} title="Nothing here yet">Your judged code shows up here.</EmptyState>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-xs text-ink-muted">
                <tr className="border-b border-line">
                  <th className="px-4 py-2 font-normal">Verdict</th>
                  <th className="py-2 pr-4 font-normal">Problem</th>
                  <th className="py-2 pr-4 font-normal">Language</th>
                  <th className="py-2 pr-4 font-normal">Tests</th>
                  <th className="hidden py-2 pr-4 font-normal md:table-cell">Time / Memory</th>
                  <th className="py-2 pr-4 font-normal">When</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {rows.map((s) => (
                  <tr key={s.id}>
                    <td className="px-4 py-2.5"><StatusBadge status={s.status} />{s.kind === "RUN" && <span className="ml-2 text-[11px] text-ink-muted">run</span>}</td>
                    <td className="py-2.5 pr-4"><Link href={`/problems/${s.problem.slug}`} className="text-ink hover:text-accent">{s.problem.title}</Link></td>
                    <td className="py-2.5 pr-4 text-ink-2">{LANGUAGE_LABELS[s.language]}</td>
                    <td className="py-2.5 pr-4 tabular-nums text-ink-2">{s.totalCount != null ? `${s.passedCount ?? 0}/${s.totalCount}` : "—"}</td>
                    <td className="hidden py-2.5 pr-4 tabular-nums text-ink-muted md:table-cell">{s.timeMs != null ? `${s.timeMs} ms` : "—"}{s.memoryKb != null ? ` · ${Math.round(s.memoryKb / 1024)} MB` : ""}</td>
                    <td className="py-2.5 pr-4 text-xs text-ink-muted"><time dateTime={s.createdAt.toISOString()}>{s.createdAt.toLocaleString("en", { dateStyle: "medium", timeStyle: "short" })}</time></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Pagination page={page} pageCount={Math.max(1, Math.ceil(total / PAGE))} href={(p) => `/submissions?kind=${sp.kind ?? "SUBMIT"}&page=${p}`} />
      </Panel>
    </div>
  );
}
