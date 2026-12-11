import Link from "next/link";
import { getCurrentUser } from "@/lib/auth";
import { listCollections } from "@/lib/collections";
import { PageHeader } from "@/components/layout/page-header";
import { Meter } from "@/components/ui/meter";

export const metadata = { title: "Lists & Study Plans" };

type Col = Awaited<ReturnType<typeof listCollections>>[number];

function Card({ c }: { c: Col }) {
  const empty = c.total === 0;
  return (
    <Link href={`/plans/${c.slug}`} className="flex flex-col gap-3 rounded-xl border border-line bg-surface p-5 transition-colors hover:border-line-strong">
      <h3 className="font-medium text-ink">{c.name}</h3>
      <p className="line-clamp-3 text-sm text-ink-muted">{c.description}</p>
      <div className="mt-auto space-y-2">
        <div className="flex justify-between text-xs text-ink-muted">
          <span>
            {c.byDifficulty.map((d) => (
              <span key={d.difficulty} className={`mr-2 ${d.difficulty === "EASY" ? "text-easy" : d.difficulty === "MEDIUM" ? "text-medium" : "text-hard"}`}>
                {d.total} {d.difficulty[0] + d.difficulty.slice(1).toLowerCase()}
              </span>
            ))}
          </span>
          <span className="tabular-nums">{empty ? "not imported" : `${c.done}/${c.total}`}</span>
        </div>
        <Meter value={c.done} total={c.total} label={`${c.name} progress`} />
        {!empty && <p className="text-[11px] text-ink-muted">{c.judged} of {c.total} judged on CodeForge</p>}
      </div>
    </Link>
  );
}

export default async function PlansPage() {
  const user = await getCurrentUser();
  const cols = await listCollections(user);
  const lists = cols.filter((c) => c.kind === "LIST");
  const plans = cols.filter((c) => c.kind === "PLAN");
  return (
    <div className="mx-auto max-w-6xl space-y-10 px-4 py-8 sm:px-6">
      <PageHeader
        title="Lists & Study Plans"
        description="Well-known problem lists and structured plans. A problem is one record that can be in many lists. Progress is shared: solving it once counts everywhere."
      />
      <section className="space-y-3">
        <h2 className="text-sm font-medium text-ink-2">Problem lists</h2>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">{lists.map((c) => <Card key={c.id} c={c} />)}</div>
      </section>
      <section className="space-y-3">
        <h2 className="text-sm font-medium text-ink-2">Study plans</h2>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">{plans.map((c) => <Card key={c.id} c={c} />)}</div>
      </section>
      <p className="text-xs text-ink-muted">
        List membership and difficulty come from NeetCode&apos;s public, MIT-licensed dataset. NeetCode 250 and company tags are not part of that dataset; an admin can import lists they are allowed to use.
      </p>
    </div>
  );
}
