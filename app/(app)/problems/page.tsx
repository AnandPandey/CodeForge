import { Suspense } from "react";
import { FileUp } from "lucide-react";
import { prisma } from "@/lib/prisma";
import { getCurrentUser } from "@/lib/auth";
import { listProblems, type ProblemFilters as Filters } from "@/lib/problems";
import { problemQuerySchema } from "@/lib/validation";
import { PageHeader } from "@/components/layout/page-header";
import { Panel } from "@/components/ui/panel";
import { ButtonLink } from "@/components/ui/form";
import { Pagination } from "@/components/ui/pagination";
import { ProblemFilters } from "@/components/problems/problem-filters";
import { ProblemTable } from "@/components/problems/problem-table";

export const metadata = { title: "Problems" };

export default async function ProblemsPage({ searchParams }: { searchParams: Promise<Record<string, string | undefined>> }) {
  const raw = await searchParams;
  const user = await getCurrentUser();
  const parsed = problemQuerySchema.safeParse(Object.fromEntries(Object.entries(raw).filter(([, v]) => v)));
  const filters = (parsed.success ? parsed.data : {}) as Filters;
  const [result, topics, totals, lists, companies] = await Promise.all([
    listProblems(user, { ...filters, pageSize: 50 }),
    prisma.topic.findMany({ orderBy: { order: "asc" }, select: { slug: true, name: true } }),
    listProblems(user, { pageSize: 1 }),
    prisma.collection.findMany({ where: { visibility: "PUBLIC", problems: { some: {} } }, orderBy: [{ kind: "asc" }, { order: "asc" }], select: { slug: true, name: true } }),
    prisma.company.findMany({ where: { problems: { some: {} } }, orderBy: { name: "asc" }, select: { slug: true, name: true } }),
  ]);
  const filtered = Object.keys(filters).some((k) => k !== "page");
  const solved = user ? (await listProblems(user, { status: "solved", pageSize: 1 })).total : 0;
  const href = (page: number) => {
    const p = new URLSearchParams(Object.entries(raw).filter(([, v]) => v) as [string, string][]);
    p.set("page", String(page));
    return `/problems?${p.toString()}`;
  };
  return (
    <div className="mx-auto max-w-7xl space-y-5 px-4 py-8 sm:px-6">
      <PageHeader
        title="Problems"
        description={
          user
            ? `${totals.total} problems available · ${solved} solved`
            : `${totals.total} problems. Sign in to track progress and submit solutions.`
        }
        actions={user && <ButtonLink href="/import" variant="secondary"><FileUp className="size-4" aria-hidden />Import from HTML</ButtonLink>}
      />
      <Suspense>
        <ProblemFilters topics={topics} lists={lists} companies={companies} signedIn={Boolean(user)} />
      </Suspense>
      <Panel title={`${result.total} ${filtered ? "matching " : ""}problem${result.total === 1 ? "" : "s"}`}>
        <ProblemTable problems={result.problems} filtered={filtered} showBookmark={Boolean(user)} />
        <Pagination page={result.page} pageCount={result.pageCount} href={href} />
      </Panel>
    </div>
  );
}
