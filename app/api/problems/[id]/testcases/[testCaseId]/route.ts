import { json, notFound, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireEditableProblem } from "@/lib/access";
import { serializeTestCaseForOwner } from "@/lib/problems";
import { checkTestInputs } from "@/lib/problem-write";
import { testCaseUpdateSchema } from "@/lib/validation";

type Ctx = { params: Promise<{ id: string; testCaseId: string }> };

async function requireTestCase(params: Ctx["params"]) {
  const user = await requireUser();
  const { id, testCaseId } = await params;
  const problem = await requireEditableProblem(user, id);
  const testCase = await prisma.testCase.findFirst({ where: { id: testCaseId, problemId: problem.id }, select: { id: true } });
  if (!testCase) throw notFound("Test case");
  return { id: testCase.id, problemId: problem.id };
}

export const PATCH = route<Ctx>(async (req, { params }) => {
  const { id, problemId } = await requireTestCase(params);
  const data = await parseBody(req, testCaseUpdateSchema);
  if (data.input !== undefined) {
    const p = await prisma.problem.findUniqueOrThrow({ where: { id: problemId }, select: { mode: true, functionSpec: true } });
    checkTestInputs(p.functionSpec, p.mode, [{ input: data.input }]);
  }
  const testCase = await prisma.testCase.update({ where: { id }, data });
  return json({ testCase: serializeTestCaseForOwner(testCase) });
});

export const DELETE = route<Ctx>(async (_req, { params }) => {
  const { id } = await requireTestCase(params);
  await prisma.testCase.delete({ where: { id } });
  return json({ deleted: true });
});
