import { prisma } from "@/lib/prisma";
import { visibleProblemWhere, type Viewer } from "@/lib/access";

/** Roadmap topics with per-user progress and difficulty distribution. */
export async function getRoadmap(viewer: Viewer) {
  const topics = await prisma.topic.findMany({
    orderBy: { order: "asc" },
    include: {
      problems: {
        where: { problem: visibleProblemWhere(viewer) },
        select: {
          problem: {
            select: { difficulty: true, states: { where: { userId: viewer?.id ?? "__guest__" }, select: { solved: true, attempts: true } } },
          },
        },
      },
    },
  });
  const rows = topics.map(({ problems, ...t }) => {
    const ps = problems.map((p) => p.problem);
    const solved = ps.filter((p) => p.states[0]?.solved).length;
    return {
      ...t,
      total: ps.length,
      solved,
      attempted: ps.filter((p) => (p.states[0]?.attempts ?? 0) > 0).length,
      difficulty: {
        EASY: ps.filter((p) => p.difficulty === "EASY").length,
        MEDIUM: ps.filter((p) => p.difficulty === "MEDIUM").length,
        HARD: ps.filter((p) => p.difficulty === "HARD").length,
      },
    };
  });
  const bySlug = new Map(rows.map((r) => [r.slug, r]));
  const complete = (slug: string) => {
    const r = bySlug.get(slug);
    return Boolean(r && r.total > 0 && r.solved === r.total);
  };
  const withStatus = rows.map((r) => {
    const unlocked = r.prerequisites.every((p) => (bySlug.get(p)?.solved ?? 0) > 0 || complete(p));
    return { ...r, unlocked, complete: complete(r.slug) };
  });
  // Recommend: unlocked, not complete, with the most progress already started; else the first unlocked incomplete.
  const recommended = withStatus
    .filter((r) => r.unlocked && !r.complete && r.total > 0)
    .sort((a, b) => b.attempted - a.attempted || a.order - b.order)
    .slice(0, 3)
    .map((r) => r.slug);
  return { topics: withStatus, recommended };
}
