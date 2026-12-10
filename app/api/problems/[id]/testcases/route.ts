import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireEditableProblem } from "@/lib/access";
import { serializeTestCaseForOwner } from "@/lib/problems";
import { checkTestInputs } from "@/lib/problem-write";
import { testCaseBulkCreateSchema } from "@/lib/validation";

type Ctx = { params: Promise<{ id: string }> };

/** Owner/admin only: hidden tests are visible to the problem's author in the editor. */
export const GET = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const { id } = await requireEditableProblem(user, (await params).id);
  const testCases = await prisma.testCase.findMany({
    where: { problemId: id },
    orderBy: [{ isSample: "desc" }, { order: "asc" }, { createdAt: "asc" }],
  });
  return json({ testCases: testCases.map(serializeTestCaseForOwner) });
});

export const POST = route<Ctx>(async (req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireEditableProblem(user, (await params).id);
  const { testCases, replace } = await parseBody(req, testCaseBulkCreateSchema);
  const problem = await prisma.problem.findUniqueOrThrow({ where: { id: problemId }, select: { mode: true, functionSpec: true } });
  checkTestInputs(problem.functionSpec, problem.mode, testCases);
  const created = await prisma.$transaction(async (tx) => {
    if (replace) await tx.testCase.deleteMany({ where: { problemId } });
    const base = replace ? 0 : await tx.testCase.count({ where: { problemId } });
    return tx.testCase.createManyAndReturn({
      data: testCases.map((tc, i) => ({ ...tc, problemId, order: tc.order ?? base + i })),
    });
  });
  return json({ testCases: created.map(serializeTestCaseForOwner) }, 201);
});
