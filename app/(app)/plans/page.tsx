import { getCurrentUser } from "@/lib/auth";
import { listCollections } from "@/lib/collections";
import { PageHeader } from "@/components/layout/page-header";
import { PlanCard } from "@/components/plans/plan-card";

export const metadata = { title: "Lists & Study Plans" };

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
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">{lists.map((c, i) => <PlanCard key={c.id} c={c} index={i} signedIn={Boolean(user)} />)}</div>
      </section>
      <section className="space-y-3">
        <h2 className="text-sm font-medium text-ink-2">Study plans</h2>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">{plans.map((c, i) => <PlanCard key={c.id} c={c} index={i + 3} signedIn={Boolean(user)} />)}</div>
      </section>
      <p className="text-xs text-ink-muted">
        List membership and difficulty ratings are compiled from NeetCode&apos;s public, MIT-licensed dataset. CodeForge 250 and company tags are not part of that dataset; an admin can import lists they are allowed to use.
      </p>
    </div>
  );
}
