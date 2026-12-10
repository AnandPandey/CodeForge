import { prisma } from "@/lib/prisma";
import { visibleProblemWhere, type Viewer } from "@/lib/access";
import type { Prisma } from "@/app/generated/prisma/client";

const planWhere = (viewer: Viewer): Prisma.StudyPlanWhereInput =>
  viewer
      ? { OR: [{ visibility: "PUBLIC" }, { ownerId: viewer.id }] }
      : { visibility: "PUBLIC" };

/** An item counts as done when its linked problem is solved, or (external items) when ticked. */
async function planItems(viewer: Viewer, planIds: string[]) {
  const items = await prisma.studyPlanItem.findMany({
    where: { planId: { in: planIds } },
    orderBy: { order: "asc" },
    include: {
      problem: {
        select: {
          id: true,
          slug: true,
          title: true,
          difficulty: true,
          visibility: true,
          isDraft: true,
          ownerId: true,
          topics: { select: { topic: { select: { slug: true, name: true } } } },
          states: { where: { userId: viewer?.id ?? "__guest__" }, select: { solved: true, attempts: true } },
        },
      },
      checks: { where: { userId: viewer?.id ?? "__guest__" }, select: { createdAt: true } },
    },
  });
  const visible = await prisma.problem.findMany({
    where: { AND: [{ id: { in: items.flatMap((i) => (i.problemId ? [i.problemId] : [])) } }, visibleProblemWhere(viewer)] },
    select: { id: true },
  });
  const ok = new Set(visible.map((p) => p.id));
  return items.map(({ problem, checks, ...item }) => {
    const linked = problem && ok.has(problem.id) ? problem : null;
    const done = linked ? Boolean(linked.states[0]?.solved) : checks.length > 0;
    return {
      ...item,
      problem: linked
        ? { slug: linked.slug, title: linked.title, difficulty: linked.difficulty, topics: linked.topics.map((t) => t.topic) }
        : null,
      attempted: Boolean(linked?.states[0]?.attempts),
      done,
    };
  });
}

export type PlanItem = Awaited<ReturnType<typeof planItems>>[number];

export async function listPlans(viewer: Viewer) {
  const plans = await prisma.studyPlan.findMany({ where: planWhere(viewer), orderBy: [{ order: "asc" }, { createdAt: "asc" }] });
  const items = await planItems(viewer, plans.map((p) => p.id));
  return plans.map((p) => {
    const mine = items.filter((i) => i.planId === p.id);
    return {
      ...p,
      total: mine.length,
      done: mine.filter((i) => i.done).length,
      byDifficulty: (["EASY", "MEDIUM", "HARD"] as const).map((d) => ({
        difficulty: d,
        total: mine.filter((i) => i.difficulty === d).length,
      })),
    };
  });
}

export async function getPlan(viewer: Viewer, slug: string) {
  const plan = await prisma.studyPlan.findFirst({ where: { AND: [{ slug }, planWhere(viewer)] } });
  if (!plan) return null;
  const items = await planItems(viewer, [plan.id]);
  const next = items.find((i) => !i.done) ?? null;
  return { ...plan, items, total: items.length, done: items.filter((i) => i.done).length, next };
}
