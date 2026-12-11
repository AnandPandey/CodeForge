import { unstable_cache } from "next/cache";
import { prisma } from "@/lib/prisma";
import type { Difficulty } from "@/app/generated/prisma/enums";

/**
 * Data that is the same for every visitor and changes rarely (which problems are in which list or topic).
 * Cached for a few minutes so that listing pages do not re-read hundreds of rows on every click; the
 * per-user part (solved / attempted) is always read fresh. Caching is off outside production so that
 * seeding and tests see changes immediately. Admin imports show up within the cache window.
 */
function cached<T extends () => Promise<unknown>>(fn: T, key: string, seconds = 300): T {
  return (process.env.NODE_ENV === "production" ? unstable_cache(fn, [key], { revalidate: seconds }) : fn) as T;
}

export type StructureItem = { problemId: string; difficulty: Difficulty; judged: boolean };

/** collectionId -> its public, published problems (for public lists and plans). */
export const publicCollectionStructure = cached(async () => {
  const rows = await prisma.collectionProblem.findMany({
    where: { collection: { visibility: "PUBLIC" }, problem: { visibility: "PUBLIC", isDraft: false } },
    select: { collectionId: true, problemId: true, problem: { select: { difficulty: true, testCases: { take: 1, select: { id: true } } } } },
  });
  const out: Record<string, StructureItem[]> = {};
  for (const r of rows) (out[r.collectionId] ??= []).push({ problemId: r.problemId, difficulty: r.problem.difficulty, judged: r.problem.testCases.length > 0 });
  return out;
}, "public-collection-structure-v1");

/** Topics plus the public, published problems in each (id and difficulty only). */
export const publicTopicStructure = cached(async () => {
  const [topics, links] = await Promise.all([
    prisma.topic.findMany({ orderBy: { order: "asc" } }),
    prisma.problemTopic.findMany({
      where: { problem: { visibility: "PUBLIC", isDraft: false } },
      select: { topicId: true, problem: { select: { id: true, difficulty: true } } },
    }),
  ]);
  const problemsByTopic: Record<string, { id: string; difficulty: Difficulty }[]> = {};
  for (const l of links) (problemsByTopic[l.topicId] ??= []).push(l.problem);
  return { topics, problemsByTopic };
}, "public-topic-structure-v1");
