import { json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { judgeHealth } from "@/lib/judge/client";

export const GET = route(async () => {
  const started = Date.now();
  try {
    await prisma.$queryRaw`SELECT 1`;
  } catch (err) {
    console.error("[health] database check failed", err);
    return json({ status: "error", database: "unreachable" }, 503);
  }
  const judge = await judgeHealth();
  return json({ status: "ok", database: "ok", dbLatencyMs: Date.now() - started, judge });
});
