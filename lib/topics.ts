import { prisma } from "@/lib/prisma";
import type { Viewer } from "@/lib/access";
import { publicTopicStructure } from "@/lib/public-data";

/** Roadmap topics with per-user progress and difficulty distribution. */
export async function getRoadmap(viewer: Viewer) {
  // Public structure is cached; per-user progress and the viewer's own unpublished problems are read fresh.
  const [{ topics, problemsByTopic }, states, own] = await Promise.all([
    publicTopicStructure(),
    viewer ? prisma.userProblemState.findMany({ where: { userId: viewer.id }, select: { problemId: true, solved: true, attempts: true } }) : [],
    viewer
      ? prisma.problem.findMany({
          where: { ownerId: viewer.id, OR: [{ visibility: { not: "PUBLIC" } }, { isDraft: true }] },
          select: { id: true, difficulty: true, topics: { select: { topicId: true } } },
        })
      : [],
  ]);
  const state = new Map(states.map((s) => [s.problemId, s]));
  const rows = topics.map((t) => {
    const ps = [...(problemsByTopic[t.id] ?? []), ...own.filter((p) => p.topics.some((x) => x.topicId === t.id)).map((p) => ({ id: p.id, difficulty: p.difficulty }))];
    return {
      ...t,
      total: ps.length,
      solved: ps.filter((p) => state.get(p.id)?.solved).length,
      attempted: ps.filter((p) => (state.get(p.id)?.attempts ?? 0) > 0).length,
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
