import { cache } from "react";
import { prisma } from "@/lib/prisma";
import { visibleProblemWhere, type Viewer } from "@/lib/access";
import { Difficulty } from "@/app/generated/prisma/enums";
import { computeStreak, dayKey, longestStreak } from "@/lib/streak";

type Bucket = { total: number; solved: number; attempted: number };
const emptyBucket = (): Bucket => ({ total: 0, solved: 0, attempted: 0 });
const pct = (solved: number, total: number) => (total === 0 ? 0 : Math.round((solved / total) * 1000) / 10);

/**
 * Everything on the dashboard, computed from the user's real records. Wrapped
 * in React `cache` so several dashboard sections share one query per request.
 */
export const getProgress = cache(async function getProgress(user: NonNullable<Viewer>) {
  const now = new Date();
  const since = new Date(now.getTime() - 365 * 86_400_000);
  const [problems, topics, submissionDays, recentSubmissions, recentSolved, continueRow, bookmarks, contests, submissionCount] =
    await Promise.all([
      prisma.problem.findMany({
        where: visibleProblemWhere(user),
        select: {
          source: true,
          difficulty: true,
          ownerId: true,
          topics: { select: { topicId: true } },
          states: { where: { userId: user.id }, select: { solved: true, attempts: true } },
        },
      }),
      prisma.topic.findMany({ orderBy: { order: "asc" }, select: { id: true, slug: true, name: true } }),
      prisma.submission.findMany({
        where: { userId: user.id, createdAt: { gte: since } },
        select: { createdAt: true, status: true, kind: true },
      }),
      prisma.submission.findMany({
        where: { userId: user.id, kind: "SUBMIT" },
        take: 8,
        orderBy: { createdAt: "desc" },
        select: {
          id: true,
          language: true,
          status: true,
          passedCount: true,
          totalCount: true,
          timeMs: true,
          createdAt: true,
          problem: { select: { slug: true, title: true } },
        },
      }),
      prisma.userProblemState.findMany({
        where: { userId: user.id, solved: true },
        orderBy: { solvedAt: "desc" },
        take: 5,
        select: { solvedAt: true, problem: { select: { slug: true, title: true, difficulty: true } } },
      }),
      prisma.userProblemState.findFirst({
        where: { userId: user.id, solved: false },
        orderBy: { updatedAt: "desc" },
        select: { attempts: true, updatedAt: true, problem: { select: { slug: true, title: true, difficulty: true } } },
      }),
      prisma.bookmark.findMany({
        where: { userId: user.id },
        orderBy: { createdAt: "desc" },
        take: 5,
        select: { problem: { select: { slug: true, title: true, difficulty: true, states: { where: { userId: user.id }, select: { solved: true } } } } },
      }),
      prisma.contest.findMany({
        where: { ownerId: user.id },
        orderBy: { updatedAt: "desc" },
        take: 6,
        select: {
          slug: true,
          title: true,
          university: true,
          year: true,
          problems: { select: { states: { where: { userId: user.id, solved: true }, select: { id: true } } } },
        },
      }),
      prisma.submission.count({ where: { userId: user.id, kind: "SUBMIT" } }),
    ]);

  const curated = emptyBucket();
  const custom = emptyBucket();
  const byDifficulty = Object.fromEntries(Object.values(Difficulty).map((d) => [d, emptyBucket()])) as Record<Difficulty, Bucket>;
  const byTopic = new Map<string, Bucket>(topics.map((t) => [t.id, emptyBucket()]));

  for (const p of problems) {
    const state = p.states[0];
    const solved = state?.solved ?? false;
    const attempted = (state?.attempts ?? 0) > 0;
    // Other users' public custom problems are not part of your personal totals.
    if (p.source === "CUSTOM" && p.ownerId !== user.id && !attempted) continue;
    const buckets = [p.source === "CURATED" ? curated : custom, byDifficulty[p.difficulty]];
    for (const t of p.topics) {
      const b = byTopic.get(t.topicId);
      if (b) buckets.push(b);
    }
    for (const b of buckets) {
      b.total++;
      if (solved) b.solved++;
      if (attempted) b.attempted++;
    }
  }

  // Activity: last 7 days, per UTC day.
  const days = new Set(submissionDays.map((s) => dayKey(s.createdAt)));
  const weekly = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(now.getTime() - (6 - i) * 86_400_000);
    const key = dayKey(d);
    const subs = submissionDays.filter((s) => dayKey(s.createdAt) === key);
    return {
      day: key,
      label: d.toLocaleDateString("en", { weekday: "short", timeZone: "UTC" }),
      submissions: subs.filter((s) => s.kind === "SUBMIT").length,
      runs: subs.filter((s) => s.kind === "RUN").length,
      accepted: subs.filter((s) => s.kind === "SUBMIT" && s.status === "ACCEPTED").length,
    };
  });

  const total = curated.total + custom.total;
  const solvedTotal = curated.solved + custom.solved;
  return {
    totalProblems: total,
    curated: { ...curated, completion: pct(curated.solved, curated.total) },
    custom: { ...custom, completion: pct(custom.solved, custom.total) },
    solvedProblems: solvedTotal,
    attemptedProblems: curated.attempted + custom.attempted,
    completion: pct(solvedTotal, total),
    totalSubmissions: submissionCount,
    byDifficulty: Object.fromEntries(Object.entries(byDifficulty).map(([d, b]) => [d, { ...b, completion: pct(b.solved, b.total) }])) as Record<
      Difficulty,
      Bucket & { completion: number }
    >,
    byTopic: topics.map((t) => {
      const b = byTopic.get(t.id)!;
      return { slug: t.slug, name: t.name, ...b, completion: pct(b.solved, b.total) };
    }),
    weekly,
    streak: computeStreak(days, now),
    longestStreak: longestStreak(days),
    activeDays: days.size,
    recentSubmissions,
    recentSolved,
    continueProblem: continueRow,
    bookmarks: bookmarks.map((b) => ({ ...b.problem, solved: Boolean(b.problem.states[0]?.solved) })),
    contests: contests.map((c) => ({
      slug: c.slug,
      title: c.title,
      university: c.university,
      year: c.year,
      total: c.problems.length,
      solved: c.problems.filter((p) => p.states.length > 0).length,
    })),
    generatedAt: now,
  };
});

export type Progress = Awaited<ReturnType<typeof getProgress>>;
