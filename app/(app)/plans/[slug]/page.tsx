import Link from "next/link";
import { notFound } from "next/navigation";
import { CheckCheck, CircleCheck, CircleDot, Circle, ExternalLink, Hourglass, Layers, Play, SquareArrowOutUpRight, Target } from "lucide-react";
import { prisma } from "@/lib/prisma";
import { getCurrentUser } from "@/lib/auth";
import { getCollection } from "@/lib/collections";
import { PageHeader } from "@/components/layout/page-header";
import { Meter } from "@/components/ui/meter";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import { ButtonLink } from "@/components/ui/form";
import { estimateMinutes, formatMinutes, planMeta } from "@/lib/plan-info";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const r = await prisma.collection.findUnique({ where: { slug: (await params).slug }, select: { name: true } });
  return { title: r?.name ?? "Not found" };
}

export default async function CollectionPage({ params, searchParams }: { params: Promise<{ slug: string }>; searchParams: Promise<{ difficulty?: string; topic?: string; show?: string }> }) {
  const { slug } = await params;
  const { difficulty, topic, show } = await searchParams;
  const user = await getCurrentUser();
  const col = await getCollection(user, slug);
  if (!col) notFound();
  const items = col.items.filter(
    (i) =>
      (!difficulty || i.problem.difficulty === difficulty) &&
      (!topic || i.problem.topics.some((t) => t.slug === topic)) &&
      (show !== "judged" || i.problem.judged) &&
      (show !== "unsolved" || !i.solved),
  );
  const sections = [...new Set(items.map((i) => i.section ?? "Problems"))];
  const topics = [...new Map(col.items.flatMap((i) => i.problem.topics).map((t) => [t.slug, t])).values()];
  const next = col.next;
  const meta = planMeta(col.slug);
  const mix = (["EASY", "MEDIUM", "HARD"] as const).map((d) => ({ difficulty: d, total: col.items.filter((i) => i.problem.difficulty === d).length }));
  const solvedMix = (["EASY", "MEDIUM", "HARD"] as const).map((d) => ({ difficulty: d, total: col.items.filter((i) => i.solved && i.problem.difficulty === d).length }));
  const minsTotal = estimateMinutes(mix);
  const minsLeft = estimateMinutes(mix, solvedMix);
  const chip = (active: boolean) => `rounded-md border px-2 py-1 text-xs ${active ? "border-accent/60 bg-accent/10 text-ink" : "border-line text-ink-muted hover:text-ink"}`;
  const q = (patch: Record<string, string | undefined>) => {
    const p = new URLSearchParams(Object.entries({ difficulty, topic, show, ...patch }).filter(([, v]) => v) as [string, string][]);
    return `/plans/${slug}${p.size ? `?${p}` : ""}`;
  };
  return (
    <div className="mx-auto max-w-5xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        back={{ href: "/plans", label: "Lists & Study Plans" }}
        title={col.name}
        description={col.description}
        actions={next && (
          <ButtonLink href={`/problems/${next.problem.slug}`}>
            <Play className="size-4" aria-hidden /> {col.done ? "Continue" : "Start"}: {next.problem.title}
          </ButtonLink>
        )}
      />
      {col.total > 0 && (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { icon: Layers, tone: "blue", label: "Problems", value: String(col.total), sub: meta ? `${meta.level} · ${meta.duration}` : "in this list" },
            { icon: CheckCheck, tone: "green", label: "Solved", value: `${col.done}/${col.total}`, sub: user ? `${Math.round((col.done / col.total) * 100)}% complete` : "log in to track progress" },
            { icon: Hourglass, tone: "amber", label: "Time left", value: formatMinutes(minsLeft), sub: `of ${formatMinutes(minsTotal)} total` },
            { icon: Target, tone: "violet", label: "Difficulty mix", value: mix.map((d) => d.total).join(" / "), sub: "easy / medium / hard" },
          ].map((st) => (
            <div key={st.label} className={`tone-${st.tone} rounded-xl border border-line bg-surface p-4`}>
              <div className="flex items-center gap-2 text-xs text-ink-muted"><span className="tone-chip inline-flex size-6 items-center justify-center rounded-md"><st.icon className="size-3.5" aria-hidden /></span>{st.label}</div>
              <p className="tone-text mt-2 text-2xl font-semibold tabular-nums">{st.value}</p>
              <p className="text-xs text-ink-muted">{st.sub}</p>
            </div>
          ))}
        </div>
      )}
      {col.total === 0 ? (
        <p className="rounded-xl border border-line bg-surface p-5 text-sm text-ink-muted">This list has no problems yet.</p>
      ) : (
        <>
          <div className="max-w-md space-y-1.5">
            <p className="text-sm text-ink-2">{col.done} of {col.total} solved</p>
            <Meter value={col.done} total={col.total} label="Progress" />
          </div>
          <div className="flex flex-wrap gap-1.5">
            <Link href={q({ difficulty: undefined })} className={chip(!difficulty)}>All difficulties</Link>
            {(["EASY", "MEDIUM", "HARD"] as const).map((d) => <Link key={d} href={q({ difficulty: d })} className={chip(difficulty === d)}>{d[0] + d.slice(1).toLowerCase()}</Link>)}
            <span className="mx-1 w-px bg-line" />
            <Link href={q({ show: undefined })} className={chip(!show)}>All</Link>
            <Link href={q({ show: "judged" })} className={chip(show === "judged")}>Judged here</Link>
            {user && <Link href={q({ show: "unsolved" })} className={chip(show === "unsolved")}>Unsolved</Link>}
            <span className="mx-1 w-px bg-line" />
            <Link href={q({ topic: undefined })} className={chip(!topic)}>All topics</Link>
            {topics.map((t) => <Link key={t.slug} href={q({ topic: t.slug })} className={chip(topic === t.slug)}>{t.name}</Link>)}
          </div>
          {sections.map((section) => {
            const rows = items.filter((i) => (i.section ?? "Problems") === section);
            return (
              <section key={section} className={`hue-${sections.indexOf(section) % 6} tone-edge overflow-hidden rounded-xl border border-line bg-surface`}>
                <header className="flex items-center justify-between gap-3 border-b border-line px-4 py-2.5">
                  <h2 className="text-sm font-medium">{section}</h2>
                  <span className="flex items-center gap-2 text-xs text-ink-muted">
                    <span className="hidden w-20 sm:block"><Meter value={rows.filter((r) => r.solved).length} total={rows.length} label={`${section} progress`} /></span>
                    <span className="tone-chip rounded-full px-2 py-0.5 font-medium tabular-nums">{rows.filter((r) => r.solved).length}/{rows.length}</span>
                  </span>
                </header>
                <ul className="divide-y divide-line">
                  {rows.map((it) => (
                    <li key={it.problem.id} className="flex items-center gap-3 px-4 py-2.5 text-sm">
                      {it.solved ? <CircleCheck className="size-4 text-good" aria-label="Solved" /> : it.attempted ? <CircleDot className="size-4 text-ink-2" aria-label="Attempted" /> : <Circle className="size-4 text-line-strong" aria-label="Not attempted" />}
                      <Link href={`/problems/${it.problem.slug}`} className="min-w-0 flex-1 truncate text-ink hover:text-accent">{it.problem.title}</Link>
                      {it.selfReported && <span className="text-[11px] text-ink-muted">self-reported</span>}
                      {it.problem.judged ? (
                        <span className="hidden text-[11px] text-ink-muted sm:inline">judged</span>
                      ) : (
                        <span className="hidden items-center gap-1 text-[11px] text-ink-muted sm:inline-flex"><SquareArrowOutUpRight className="size-3" aria-hidden />link</span>
                      )}
                      {it.problem.externalUrl && (
                        <a href={it.problem.externalUrl} target="_blank" rel="noopener noreferrer" className="text-ink-muted hover:text-ink" aria-label={`Open ${it.problem.title} on the original site`}>
                          <ExternalLink className="size-3.5" aria-hidden />
                        </a>
                      )}
                      <DifficultyBadge difficulty={it.problem.difficulty} />
                    </li>
                  ))}
                </ul>
              </section>
            );
          })}
          {items.length === 0 && <p className="text-sm text-ink-muted">No items match these filters.</p>}
        </>
      )}
      {col.attribution && <p className="text-xs text-ink-muted">{col.attribution}{col.sourceUrl && <> <a className="underline" href={col.sourceUrl} target="_blank" rel="noopener noreferrer">Source</a>.</>}</p>}
    </div>
  );
}
