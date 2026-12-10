import { requireUserPage } from "@/lib/auth";
import { listProblems } from "@/lib/problems";
import { PageHeader } from "@/components/layout/page-header";
import { Panel } from "@/components/ui/panel";
import { ProblemTable } from "@/components/problems/problem-table";

export const metadata = { title: "Bookmarks" };

export default async function BookmarksPage({ searchParams }: { searchParams: Promise<{ difficulty?: "EASY" | "MEDIUM" | "HARD"; status?: "solved" | "attempted" | "unattempted" }> }) {
  const user = await requireUserPage("/bookmarks");
  const { difficulty, status } = await searchParams;
  const { problems } = await listProblems(user, { bookmarked: true, difficulty, status, pageSize: 200 });
  const chip = (href: string, label: string, active: boolean) => (
    <a href={href} className={`rounded-md border px-2 py-1 text-xs ${active ? "border-accent/60 bg-accent/10 text-ink" : "border-line text-ink-muted hover:text-ink"}`}>{label}</a>
  );
  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader title="Bookmarks" description="Problems you saved for later." />
      <div className="flex flex-wrap gap-1.5">
        {chip("/bookmarks", "All", !difficulty && !status)}
        {(["EASY", "MEDIUM", "HARD"] as const).map((d) => chip(`/bookmarks?difficulty=${d}`, d[0] + d.slice(1).toLowerCase(), difficulty === d))}
        {chip("/bookmarks?status=unattempted", "Not attempted", status === "unattempted")}
        {chip("/bookmarks?status=solved", "Solved", status === "solved")}
      </div>
      <Panel title={`${problems.length} bookmarked`}>
        <ProblemTable problems={problems} filtered={Boolean(difficulty || status)} showBookmark emptyAction={<p>Use the bookmark icon on any problem to save it here.</p>} />
      </Panel>
    </div>
  );
}
