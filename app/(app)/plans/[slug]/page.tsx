import { prisma } from "@/lib/prisma";
import Link from "next/link";
import { notFound } from "next/navigation";
import { CircleCheck, CircleDot, Circle, ExternalLink, Play } from "lucide-react";
import { getCurrentUser } from "@/lib/auth";
import { getPlan } from "@/lib/plans";
import { PageHeader } from "@/components/layout/page-header";
import { Meter } from "@/components/ui/meter";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import { ButtonLink } from "@/components/ui/form";
import { PlanCheck } from "@/components/plans/plan-check";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const p = await params;
  const r = await prisma.studyPlan.findUnique({ where: { slug: p.slug }, select: { name: true } });
  return { title: r?.name ?? "Not found" };
}

export default async function PlanPage({ params, searchParams }: { params: Promise<{ slug: string }>; searchParams: Promise<{ difficulty?: string; topic?: string }> }) {
  const { slug } = await params;
  const { difficulty, topic } = await searchParams;
  const user = await getCurrentUser();
  const plan = await getPlan(user, slug);
  if (!plan) notFound();
  const items = plan.items.filter((i) => (!difficulty || i.difficulty === difficulty) && (!topic || i.problem?.topics.some((t) => t.slug === topic)));
  const sections = [...new Set(items.map((i) => i.section))];
  const topics = [...new Map(plan.items.flatMap((i) => i.problem?.topics ?? []).map((t) => [t.slug, t])).values()];
  const nextHref = plan.next ? (plan.next.problem ? `/problems/${plan.next.problem.slug}` : plan.next.externalUrl) : null;
  const chip = (active: boolean) => `rounded-md border px-2 py-1 text-xs ${active ? "border-accent/60 bg-accent/10 text-ink" : "border-line text-ink-muted hover:text-ink"}`;
  const q = (patch: Record<string, string | undefined>) => {
    const p = new URLSearchParams(Object.entries({ difficulty, topic, ...patch }).filter(([, v]) => v) as [string, string][]);
    return `/plans/${slug}${p.size ? `?${p}` : ""}`;
  };
  return (
    <div className="mx-auto max-w-5xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        back={{ href: "/plans", label: "Study Plans" }}
        title={plan.name}
        description={plan.description}
        actions={nextHref && user && (
          <ButtonLink href={nextHref} target={plan.next?.problem ? undefined : "_blank"}>
            <Play className="size-4" aria-hidden /> {plan.done ? "Continue" : "Start"}: {plan.next!.title}
          </ButtonLink>
        )}
      />
      <div className="max-w-md space-y-1.5">
        <p className="text-sm text-ink-2">{plan.done} of {plan.total} done</p>
        <Meter value={plan.done} total={plan.total} label="Plan progress" />
      </div>
      <div className="flex flex-wrap gap-1.5">
        <Link href={q({ difficulty: undefined })} className={chip(!difficulty)}>All difficulties</Link>
        {(["EASY", "MEDIUM", "HARD"] as const).map((d) => <Link key={d} href={q({ difficulty: d })} className={chip(difficulty === d)}>{d[0] + d.slice(1).toLowerCase()}</Link>)}
        {topics.length > 0 && <span className="mx-1 w-px bg-line" />}
        {topics.length > 0 && <Link href={q({ topic: undefined })} className={chip(!topic)}>All topics</Link>}
        {topics.map((t) => <Link key={t.slug} href={q({ topic: t.slug })} className={chip(topic === t.slug)}>{t.name}</Link>)}
      </div>
      {sections.map((section) => {
        const rows = items.filter((i) => i.section === section);
        return (
          <section key={section} className="rounded-xl border border-line bg-surface">
            <header className="flex items-center justify-between border-b border-line px-4 py-2.5">
              <h2 className="text-sm font-medium">{section}</h2>
              <span className="text-xs text-ink-muted">{rows.filter((r) => r.done).length}/{rows.length}</span>
            </header>
            <ul className="divide-y divide-line">
              {rows.map((it) => (
                <li key={it.id} className="flex items-center gap-3 px-4 py-2.5 text-sm">
                  {it.problem ? (
                    it.done ? <CircleCheck className="size-4 text-good" aria-label="Solved" /> : it.attempted ? <CircleDot className="size-4 text-ink-2" aria-label="Attempted" /> : <Circle className="size-4 text-line-strong" aria-label="Not attempted" />
                  ) : (
                    <PlanCheck planSlug={plan.slug} itemId={it.id} initial={it.done} disabled={!user} />
                  )}
                  <span className="min-w-0 flex-1">
                    {it.problem ? (
                      <Link href={`/problems/${it.problem.slug}`} className="text-ink hover:text-accent">{it.title}</Link>
                    ) : (
                      <span className="text-ink-2">{it.title}</span>
                    )}
                    {it.problem && it.problem.title !== it.title && <span className="ml-2 text-xs text-ink-muted">practice here: {it.problem.title}</span>}
                  </span>
                  {it.externalUrl && (
                    <a href={it.externalUrl} target="_blank" rel="noopener noreferrer" className="text-ink-muted hover:text-ink" aria-label={`Open ${it.title} externally`}>
                      <ExternalLink className="size-3.5" aria-hidden />
                    </a>
                  )}
                  <DifficultyBadge difficulty={it.difficulty} />
                </li>
              ))}
            </ul>
          </section>
        );
      })}
      {items.length === 0 && <p className="text-sm text-ink-muted">No items match these filters.</p>}
    </div>
  );
}
