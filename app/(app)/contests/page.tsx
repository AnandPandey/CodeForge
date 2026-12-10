import Link from "next/link";
import { FileUp, Lock, Plus, Search, Trophy } from "lucide-react";
import { getCurrentUser } from "@/lib/auth";
import { listContests } from "@/lib/contests";
import { PageHeader } from "@/components/layout/page-header";
import { ButtonLink } from "@/components/ui/form";
import { EmptyState } from "@/components/ui/empty-state";
import { Meter } from "@/components/ui/meter";
import { ContestImportButton } from "@/components/contests/contest-import";

export const metadata = { title: "Contest Archive" };

export default async function ContestsPage({ searchParams }: { searchParams: Promise<{ q?: string; mine?: string }> }) {
  const { q, mine } = await searchParams;
  const user = await getCurrentUser();
  const contests = await listContests(user, { q: q?.trim() || undefined, mine: mine === "true" });
  const tab = (active: boolean) => `rounded-md px-3 py-1.5 text-sm ${active ? "bg-surface-2 text-ink" : "text-ink-muted hover:text-ink"}`;
  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        title="University Contest Archive"
        description="Past contest problems imported from HTML, organized by contest. Private archives are visible only to you; public ones are shared with everyone."
        actions={
          user && (
            <>
              <ContestImportButton />
              <ButtonLink variant="secondary" href="/import"><FileUp className="size-4" aria-hidden />Import HTML</ButtonLink>
              <ButtonLink href="/contests/new"><Plus className="size-4" aria-hidden />New contest</ButtonLink>
            </>
          )
        }
      />
      <div className="flex flex-wrap items-center gap-2">
        {user && (
          <div className="flex gap-1">
            <Link href={`/contests${q ? `?q=${encodeURIComponent(q)}` : ""}`} className={tab(mine !== "true")}>All</Link>
            <Link href={`/contests?mine=true${q ? `&q=${encodeURIComponent(q)}` : ""}`} className={tab(mine === "true")}>Mine</Link>
          </div>
        )}
        <form className="relative ml-auto" role="search">
          {mine === "true" && <input type="hidden" name="mine" value="true" />}
          <Search className="pointer-events-none absolute top-1/2 left-2.5 size-3.5 -translate-y-1/2 text-ink-muted" aria-hidden />
          <input name="q" defaultValue={q} placeholder="Search contests or universities" aria-label="Search contests" className="h-9 w-64 rounded-md border border-line bg-surface pr-3 pl-8 text-sm text-ink placeholder:text-ink-muted focus:border-accent focus:outline-none" />
        </form>
      </div>
      {contests.length === 0 ? (
        <div className="rounded-xl border border-line bg-surface">
          <EmptyState icon={Trophy} title={q ? `No contests match “${q}”` : "No contests yet"}>
            {user ? (
              <p>Create a contest, then upload its problem pages. CodeForge extracts each statement and turns it into a judgeable problem.</p>
            ) : (
              <p><Link href="/login?next=/contests" className="text-accent hover:underline">Log in</Link> to build your own private contest archive.</p>
            )}
          </EmptyState>
        </div>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {contests.map((c) => (
            <Link key={c.id} href={`/contests/${c.slug}`} className="flex flex-col gap-3 rounded-xl border border-line bg-surface p-4 transition-colors hover:border-line-strong">
              <div className="flex items-start justify-between gap-2">
                <h2 className="font-medium text-ink">{c.title}</h2>
                {c.visibility === "PRIVATE" && <Lock className="size-3.5 shrink-0 text-ink-muted" aria-label="Private" />}
              </div>
              <p className="text-xs text-ink-muted">{[c.university, c.year, c.round].filter(Boolean).join(" · ") || "—"}</p>
              <div className="mt-auto space-y-1.5">
                <div className="flex justify-between text-xs text-ink-muted"><span>{c.problemCount} problem{c.problemCount === 1 ? "" : "s"}</span>{user && <span>{c.solvedCount} solved</span>}</div>
                {user && <Meter value={c.solvedCount} total={c.problemCount} label={`${c.title} completion`} />}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
