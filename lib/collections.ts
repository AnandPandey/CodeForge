import { prisma } from "@/lib/prisma";
import { visibleProblemWhere, type Viewer } from "@/lib/access";
import { publicCollectionStructure } from "@/lib/public-data";
import type { Prisma } from "@/app/generated/prisma/client";

const collectionWhere = (viewer: Viewer): Prisma.CollectionWhereInput =>
  viewer ? { OR: [{ visibility: "PUBLIC" }, { ownerId: viewer.id }] } : { visibility: "PUBLIC" };

const NOBODY = "__guest__";

/** Collection items with the viewer's progress. Only problems the viewer may see are included. */
async function items(viewer: Viewer, collectionIds: string[]) {
  const rows = await prisma.collectionProblem.findMany({
    where: { collectionId: { in: collectionIds }, problem: visibleProblemWhere(viewer) },
    orderBy: { order: "asc" },
    select: {
      collectionId: true,
      order: true,
      section: true,
      problem: {
        select: {
          id: true,
          slug: true,
          title: true,
          difficulty: true,
          externalUrl: true,
          altUrl: true,
          topics: { select: { topic: { select: { slug: true, name: true } } } },
          states: { where: { userId: viewer?.id ?? NOBODY }, select: { solved: true, attempts: true, selfReported: true } },
          _count: { select: { testCases: true } },
        },
      },
    },
  });
  return rows.map(({ problem, ...r }) => ({
    ...r,
    problem: {
      id: problem.id,
      slug: problem.slug,
      title: problem.title,
      difficulty: problem.difficulty,
      externalUrl: problem.externalUrl,
      altUrl: problem.altUrl,
      topics: problem.topics.map((t) => t.topic),
      judged: problem._count.testCases > 0,
    },
    solved: Boolean(problem.states[0]?.solved),
    selfReported: Boolean(problem.states[0]?.selfReported),
    attempted: (problem.states[0]?.attempts ?? 0) > 0,
  }));
}

export type CollectionItem = Awaited<ReturnType<typeof items>>[number];

export async function listCollections(viewer: Viewer) {
  // Public lists and plans use the cached structure plus the viewer's solved set (one small query).
  // Collections the viewer owns privately fall back to loading their items directly.
  const [cols, structure, solvedRows] = await Promise.all([
    prisma.collection.findMany({ where: collectionWhere(viewer), orderBy: [{ kind: "asc" }, { order: "asc" }, { createdAt: "asc" }] }),
    publicCollectionStructure(),
    viewer ? prisma.userProblemState.findMany({ where: { userId: viewer.id, solved: true }, select: { problemId: true } }) : [],
  ]);
  const solved = new Set(solvedRows.map((r) => r.problemId));
  const privateIds = cols.filter((c) => c.visibility !== "PUBLIC").map((c) => c.id);
  const privateItems = privateIds.length ? await items(viewer, privateIds) : [];
  const difficulties = ["EASY", "MEDIUM", "HARD"] as const;
  return cols.map((c) => {
    const mine =
      c.visibility === "PUBLIC"
        ? (structure[c.id] ?? []).map((i) => ({ difficulty: i.difficulty, judged: i.judged, solved: solved.has(i.problemId) }))
        : privateItems.filter((i) => i.collectionId === c.id).map((i) => ({ difficulty: i.problem.difficulty, judged: i.problem.judged, solved: i.solved }));
    return {
      ...c,
      total: mine.length,
      done: mine.filter((i) => i.solved).length,
      judged: mine.filter((i) => i.judged).length,
      byDifficulty: difficulties.map((d) => ({ difficulty: d, total: mine.filter((i) => i.difficulty === d).length })),
    };
  });
}

export async function getCollection(viewer: Viewer, slug: string) {
  const col = await prisma.collection.findFirst({ where: { AND: [{ slug }, collectionWhere(viewer)] } });
  if (!col) return null;
  const list = await items(viewer, [col.id]);
  return {
    ...col,
    items: list,
    total: list.length,
    done: list.filter((i) => i.solved).length,
    next: list.find((i) => !i.solved) ?? null,
  };
}
