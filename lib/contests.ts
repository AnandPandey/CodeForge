import { cache } from "react";
import { prisma } from "@/lib/prisma";
import { byIdOrSlug, canEditContest, visibleContestWhere, visibleProblemWhere, type Viewer } from "@/lib/access";
import { problemSummarySelect, serializeProblemSummary } from "@/lib/problems";

/** A contest with its (visible) problems in contest order, or null. */
export const getContest = cache(async (viewer: Viewer, key: string) => {
  const contest = await prisma.contest.findFirst({
    where: { AND: [byIdOrSlug(key), visibleContestWhere(viewer)] },
    include: { owner: { select: { name: true, username: true } } },
  });
  if (!contest) return null;
  const problems = await prisma.problem.findMany({
    where: { AND: [{ contestId: contest.id }, visibleProblemWhere(viewer)] },
    orderBy: [{ order: "asc" }, { label: "asc" }, { createdAt: "asc" }],
    select: problemSummarySelect(viewer),
  });
  const list = problems.map(serializeProblemSummary);
  return {
    ...contest,
    problems: list,
    solvedCount: list.filter((p) => p.state?.solved).length,
    canEdit: canEditContest(viewer, contest),
    loadedAt: new Date(),
  };
});

export async function listContests(viewer: Viewer, opts: { q?: string; mine?: boolean } = {}) {
  const contests = await prisma.contest.findMany({
    where: {
      AND: [
        visibleContestWhere(viewer),
        opts.mine && viewer ? { ownerId: viewer.id } : {},
        opts.q
          ? {
              OR: [
                { title: { contains: opts.q, mode: "insensitive" } },
                { university: { contains: opts.q, mode: "insensitive" } },
                { round: { contains: opts.q, mode: "insensitive" } },
              ],
            }
          : {},
      ],
    },
    orderBy: [{ year: { sort: "desc", nulls: "last" } }, { startTime: { sort: "desc", nulls: "last" } }, { createdAt: "desc" }],
    include: {
      owner: { select: { name: true } },
      problems: {
        where: visibleProblemWhere(viewer),
        select: { id: true, states: { where: { userId: viewer?.id ?? "__guest__", solved: true }, select: { id: true } } },
      },
    },
  });
  return contests.map(({ problems, ...c }) => ({
    ...c,
    problemCount: problems.length,
    solvedCount: problems.filter((p) => p.states.length > 0).length,
    canEdit: canEditContest(viewer, c),
  }));
}

export async function listContestOptions(viewer: Viewer) {
  if (!viewer) return [];
  return prisma.contest.findMany({
    where: { ownerId: viewer.id },
    select: { id: true, title: true, slug: true },
    orderBy: [{ createdAt: "desc" }],
  });
}
