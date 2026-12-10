import Link from "next/link";
import { ArrowRight, Bookmark, CircleCheck, Flame, History, Play, Trophy } from "lucide-react";
import { requireUserPage } from "@/lib/auth";
import { getProgress } from "@/lib/progress";
import { formatRelative } from "@/lib/format";
import { LANGUAGE_LABELS } from "@/constants/languages";
import { Panel } from "@/components/ui/panel";
import { Meter } from "@/components/ui/meter";
import { DifficultyBadge, DIFFICULTY_META } from "@/components/ui/difficulty-badge";
import { StatusBadge } from "@/components/ui/status-badge";
import { EmptyState } from "@/components/ui/empty-state";
import { ButtonLink } from "@/components/ui/form";
import { ActivityChart } from "@/components/dashboard/activity-chart";
import { DevVerifyNotice } from "@/components/dashboard/dev-verify-notice";

export const metadata = { title: "Dashboard" };

function Stat({ label, value, sub }: { label: string; value: string | number; sub?: React.ReactNode }) {
  return (
    <div className="rounded-xl border border-line bg-surface p-4">
      <p className="text-xs text-ink-muted">{label}</p>
      <p className="mt-1 text-2xl font-semibold tracking-tight tabular-nums text-ink">{value}</p>
      {sub && <div className="mt-1 text-xs text-ink-muted">{sub}</div>}
    </div>
  );
}

export default async function DashboardPage() {
  const user = await requireUserPage("/dashboard");
  const p = await getProgress(user);
  const now = p.generatedAt.getTime();
  const isNew = p.totalSubmissions === 0 && p.attemptedProblems === 0;

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Welcome{user.name ? `, ${user.name.split(" ")[0]}` : ""}</h1>
          <p className="mt-1 text-sm text-ink-muted">
            {isNew ? "Pick a topic on the roadmap or import a contest problem to get started." : "Here is where you stand."}
          </p>
        </div>
        <div className="flex gap-2">
          {p.continueProblem ? (
            <ButtonLink href={`/problems/${p.continueProblem.problem.slug}`}>
              <Play className="size-4" aria-hidden /> Continue: {p.continueProblem.problem.title}
            </ButtonLink>
          ) : (
            <ButtonLink href="/roadmap">
              <Play className="size-4" aria-hidden /> Start the roadmap
            </ButtonLink>
          )}
        </div>
      </div>

      <DevVerifyNotice verified={Boolean(user.emailVerified)} />

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
        <Stat label="Problems available" value={p.totalProblems} sub={`${p.curated.total} curated · ${p.custom.total} yours`} />
        <Stat label="Solved" value={p.solvedProblems} sub={<Meter value={p.solvedProblems} total={p.totalProblems} label="Overall completion" className="mt-2" />} />
        <Stat label="Attempted" value={p.attemptedProblems} sub={`${p.attemptedProblems - p.solvedProblems} not yet solved`} />
        <Stat label="Submissions" value={p.totalSubmissions} sub={`${p.activeDays} active day${p.activeDays === 1 ? "" : "s"} this year`} />
        <Stat
          label="Current streak"
          value={`${p.streak} day${p.streak === 1 ? "" : "s"}`}
          sub={
            <span className="inline-flex items-center gap-1">
              <Flame className="size-3.5 text-serious" aria-hidden /> Longest: {p.longestStreak}
            </span>
          }
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Panel title="Last 7 days" className="lg:col-span-2">
          <div className="p-4">
            <ActivityChart data={p.weekly} />
            <p className="mt-2 text-xs text-ink-muted">Darker bars are submissions, lighter bars are runs. Days are in UTC.</p>
          </div>
        </Panel>
        <Panel title="By difficulty">
          <div className="space-y-4 p-4">
            {(["EASY", "MEDIUM", "HARD"] as const).map((d) => {
              const b = p.byDifficulty[d];
              return (
                <div key={d} className="space-y-1.5">
                  <div className="flex items-center justify-between text-sm">
                    <DifficultyBadge difficulty={d} />
                    <span className="tabular-nums text-ink-2">
                      {b.solved} / {b.total}
                    </span>
                  </div>
                  <Meter value={b.solved} total={b.total} label={`${DIFFICULTY_META[d].label} completion`} />
                </div>
              );
            })}
          </div>
        </Panel>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Panel title="Topic progress" action={<Link href="/roadmap" className="text-xs text-ink-muted hover:text-ink">Roadmap →</Link>} className="lg:col-span-2">
          <ul className="grid gap-x-6 gap-y-3 p-4 sm:grid-cols-2">
            {p.byTopic.map((t) => (
              <li key={t.slug} className="space-y-1">
                <div className="flex items-center justify-between text-sm">
                  <Link href={`/roadmap/${t.slug}`} className="text-ink-2 hover:text-ink">{t.name}</Link>
                  <span className="text-xs tabular-nums text-ink-muted">{t.solved}/{t.total}</span>
                </div>
                <Meter value={t.solved} total={t.total} label={`${t.name} completion`} />
              </li>
            ))}
          </ul>
        </Panel>
        <div className="space-y-6">
          <Panel title="Recently solved">
            {p.recentSolved.length === 0 ? (
              <EmptyState icon={CircleCheck} title="Nothing solved yet">Your accepted problems show up here.</EmptyState>
            ) : (
              <ul className="divide-y divide-line">
                {p.recentSolved.map((s) => (
                  <li key={s.problem.slug} className="flex items-center justify-between gap-3 px-4 py-2.5 text-sm">
                    <Link href={`/problems/${s.problem.slug}`} className="truncate text-ink hover:text-accent">{s.problem.title}</Link>
                    <span className="shrink-0 text-xs text-ink-muted">{s.solvedAt ? formatRelative(s.solvedAt, now) : ""}</span>
                  </li>
                ))}
              </ul>
            )}
          </Panel>
          <Panel title="Bookmarks" action={<Link href="/bookmarks" className="text-xs text-ink-muted hover:text-ink">All →</Link>}>
            {p.bookmarks.length === 0 ? (
              <EmptyState icon={Bookmark} title="No bookmarks">Bookmark problems from the explorer or the workspace.</EmptyState>
            ) : (
              <ul className="divide-y divide-line">
                {p.bookmarks.map((b) => (
                  <li key={b.slug} className="flex items-center justify-between gap-3 px-4 py-2.5 text-sm">
                    <Link href={`/problems/${b.slug}`} className="truncate text-ink hover:text-accent">{b.title}</Link>
                    {b.solved ? <CircleCheck className="size-4 shrink-0 text-good" aria-label="Solved" /> : <DifficultyBadge difficulty={b.difficulty} />}
                  </li>
                ))}
              </ul>
            )}
          </Panel>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Panel title="Recent submissions" action={<Link href="/submissions" className="text-xs text-ink-muted hover:text-ink">All →</Link>}>
          {p.recentSubmissions.length === 0 ? (
            <EmptyState icon={History} title="No submissions yet">Open a problem, write a solution and press Submit.</EmptyState>
          ) : (
            <ul className="divide-y divide-line">
              {p.recentSubmissions.map((s) => (
                <li key={s.id} className="flex items-center gap-3 px-4 py-2.5 text-sm">
                  <div className="w-40 shrink-0"><StatusBadge status={s.status} /></div>
                  <Link href={`/problems/${s.problem.slug}`} className="min-w-0 flex-1 truncate text-ink hover:text-accent">{s.problem.title}</Link>
                  <span className="hidden text-xs text-ink-muted sm:inline">{LANGUAGE_LABELS[s.language]}</span>
                  <span className="shrink-0 text-xs text-ink-muted">{formatRelative(s.createdAt, now)}</span>
                </li>
              ))}
            </ul>
          )}
        </Panel>
        <Panel title="Your contest archive" action={<Link href="/contests?mine=true" className="text-xs text-ink-muted hover:text-ink">All →</Link>}>
          {p.contests.length === 0 ? (
            <EmptyState icon={Trophy} title="No contests yet">
              <p>Import university contest problems from HTML and practice them with a real judge.</p>
              <div className="mt-3"><ButtonLink href="/import" className="py-1.5 text-xs">Import problems <ArrowRight className="size-3.5" aria-hidden /></ButtonLink></div>
            </EmptyState>
          ) : (
            <ul className="divide-y divide-line">
              {p.contests.map((c) => (
                <li key={c.slug} className="space-y-1.5 px-4 py-3">
                  <div className="flex items-center justify-between gap-3 text-sm">
                    <Link href={`/contests/${c.slug}`} className="truncate text-ink hover:text-accent">{c.title}</Link>
                    <span className="shrink-0 text-xs tabular-nums text-ink-muted">{c.solved}/{c.total} solved</span>
                  </div>
                  <Meter value={c.solved} total={c.total} label={`${c.title} completion`} />
                </li>
              ))}
            </ul>
          )}
        </Panel>
      </div>
    </div>
  );
}
