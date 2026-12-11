import { json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { getCurrentUser } from "@/lib/auth";
import { visibleContestWhere, visibleProblemWhere } from "@/lib/access";

/** Global search (Ctrl+K): problems (title, tags, topics), topics, study plans, contests. */
export const GET = route(async (req) => {
  const viewer = await getCurrentUser();
  const q = (new URL(req.url).searchParams.get("q") ?? "").trim().slice(0, 100);
  if (!q) return json({ problems: [], topics: [], plans: [], contests: [] });
  const ci = { contains: q, mode: "insensitive" as const };
  const [problems, topics, plans, contests] = await Promise.all([
    prisma.problem.findMany({
      where: {
        AND: [
          visibleProblemWhere(viewer),
          { OR: [{ title: ci }, { tags: { has: q.toLowerCase() } }, { topics: { some: { topic: { name: ci } } } }, { contest: { title: ci } }] },
        ],
      },
      select: { slug: true, title: true, difficulty: true, source: true, contest: { select: { title: true } } },
      take: 8,
      orderBy: [{ source: "asc" }, { order: "asc" }],
    }),
    prisma.topic.findMany({ where: { OR: [{ name: ci }, { description: ci }] }, select: { slug: true, name: true }, take: 5 }),
    prisma.collection.findMany({
      where: {
        AND: [
          viewer ? { OR: [{ visibility: "PUBLIC" }, { ownerId: viewer.id }] } : { visibility: "PUBLIC" },
          { OR: [{ name: ci }, { description: ci }] },
        ],
      },
      select: { slug: true, name: true },
      take: 5,
    }),
    prisma.contest.findMany({
      where: { AND: [visibleContestWhere(viewer), { OR: [{ title: ci }, { university: ci }, { round: ci }] }] },
      select: { slug: true, title: true, university: true, year: true },
      take: 5,
    }),
  ]);
  return json({ problems, topics, plans, contests });
});
