import { json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { judgeHealth } from "@/lib/judge/client";

/** Time one async step in milliseconds. */
async function ms(step: () => Promise<unknown>) {
  const t = performance.now();
  await step();
  return Math.round(performance.now() - t);
}

export const GET = route(async (req) => {
  const started = Date.now();
  try {
    await prisma.$queryRaw`SELECT 1`;
  } catch (err) {
    console.error("[health] database check failed", err);
    return json({ status: "error", database: "unreachable" }, 503);
  }
  const dbLatencyMs = Date.now() - started;
  // ?deep=1 times a few representative queries from inside the deployment, to separate connection
  // setup (first query on a cold instance) from per-query cost. Exposes timings only, no data.
  if (new URL(req.url).searchParams.get("deep") === "1") {
    const timings = {
      selectOneWarm: await ms(() => prisma.$queryRaw`SELECT 1`),
      countProblems: await ms(() => prisma.problem.count({ where: { visibility: "PUBLIC", isDraft: false } })),
      topics: await ms(() => prisma.topic.findMany({ select: { id: true } })),
      problemsPage: await ms(() => prisma.problem.findMany({ where: { visibility: "PUBLIC", isDraft: false }, take: 50, select: { id: true, slug: true, title: true, topics: { select: { topic: { select: { slug: true } } } } } })),
      parallel5: await ms(() => Promise.all(Array.from({ length: 5 }, () => prisma.$queryRaw`SELECT 1`))),
    };
    return json({ status: "ok", database: "ok", dbLatencyMs, timings });
  }
  const judge = await judgeHealth();
  return json({ status: "ok", database: "ok", dbLatencyMs, judge });
});
