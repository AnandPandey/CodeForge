import Link from "next/link";
import { getCurrentUser } from "@/lib/auth";
import { listPlans } from "@/lib/plans";
import { PageHeader } from "@/components/layout/page-header";
import { Meter } from "@/components/ui/meter";

export const metadata = { title: "Study Plans" };

export default async function PlansPage() {
  const user = await getCurrentUser();
  const plans = await listPlans(user);
  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader title="Study Plans" description="Structured problem lists. Progress comes from your accepted submissions; external reference items can be ticked off manually." />
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {plans.map((p) => (
          <Link key={p.id} href={`/plans/${p.slug}`} className="flex flex-col gap-3 rounded-xl border border-line bg-surface p-5 transition-colors hover:border-line-strong">
            <h2 className="font-medium text-ink">{p.name}</h2>
            <p className="line-clamp-3 text-sm text-ink-muted">{p.description}</p>
            <div className="mt-auto space-y-2">
              <div className="flex justify-between text-xs text-ink-muted">
                <span>
                  {p.byDifficulty.map((d) => (
                    <span key={d.difficulty} className={`mr-2 ${d.difficulty === "EASY" ? "text-easy" : d.difficulty === "MEDIUM" ? "text-medium" : "text-hard"}`}>
                      {d.total} {d.difficulty[0] + d.difficulty.slice(1).toLowerCase()}
                    </span>
                  ))}
                </span>
                <span className="tabular-nums">{p.done}/{p.total}</span>
              </div>
              <Meter value={p.done} total={p.total} label={`${p.name} progress`} />
            </div>
          </Link>
        ))}
      </div>
      <p className="text-xs text-ink-muted">
        NeetCode 150/250 are proprietary curations and are not bundled. If you have such a list, an admin can import it as a plan from the Admin page (titles + links).
      </p>
    </div>
  );
}
