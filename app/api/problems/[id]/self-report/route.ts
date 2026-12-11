import { ApiError, json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireVisibleProblem } from "@/lib/access";

type Ctx = { params: Promise<{ id: string }> };

/**
 * Mark / unmark a problem CodeForge cannot judge (no tests) as solved elsewhere.
 * Judged problems are only ever solved by an Accepted submission.
 */
async function target(ctx: Ctx) {
  const user = await requireUser();
  const { id } = await requireVisibleProblem(user, (await ctx.params).id);
  const tests = await prisma.testCase.count({ where: { problemId: id } });
  if (tests > 0) throw new ApiError(400, "judged_problem", "This problem is judged here: submit an accepted solution to mark it solved");
  return { user, id };
}

export const PUT = route<Ctx>(async (_req, ctx) => {
  const { user, id } = await target(ctx);
  const now = new Date();
  await prisma.userProblemState.upsert({
    where: { userId_problemId: { userId: user.id, problemId: id } },
    create: { userId: user.id, problemId: id, solved: true, selfReported: true, solvedAt: now },
    update: { solved: true, selfReported: true, solvedAt: now },
  });
  return json({ solved: true });
});

export const DELETE = route<Ctx>(async (_req, ctx) => {
  const { user, id } = await target(ctx);
  await prisma.userProblemState.updateMany({ where: { userId: user.id, problemId: id, selfReported: true }, data: { solved: false, selfReported: false, solvedAt: null } });
  return json({ solved: false });
});
