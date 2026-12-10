import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { getCurrentUser, requireUser } from "@/lib/auth";
import { requireEditableProblem, requireVisibleProblem } from "@/lib/access";
import { problemDetailInclude, serializeProblemDetail } from "@/lib/problems";
import { updateProblem } from "@/lib/problem-write";
import { problemUpdateSchema } from "@/lib/validation";

type Ctx = { params: Promise<{ id: string }> };

export const GET = route<Ctx>(async (_req, { params }) => {
  const viewer = await getCurrentUser();
  const { id } = await requireVisibleProblem(viewer, (await params).id);
  const problem = await prisma.problem.findUniqueOrThrow({ where: { id }, include: problemDetailInclude(viewer) });
  return json({ problem: serializeProblemDetail(problem, viewer) });
});

export const PATCH = route<Ctx>(async (req, { params }) => {
  const user = await requireUser();
  const { id } = await requireEditableProblem(user, (await params).id);
  const problem = await updateProblem(user, id, await parseBody(req, problemUpdateSchema));
  return json({ problem });
});

/** Deletes the problem and, via cascade, its test cases, submissions and progress. */
export const DELETE = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const { id } = await requireEditableProblem(user, (await params).id);
  await prisma.problem.delete({ where: { id } });
  return json({ deleted: true });
});
