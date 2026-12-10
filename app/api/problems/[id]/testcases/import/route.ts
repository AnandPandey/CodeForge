import { ApiError, json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireEditableProblem } from "@/lib/access";
import { serializeTestCaseForOwner } from "@/lib/problems";
import { checkTestInputs } from "@/lib/problem-write";
import { parseTestUpload } from "@/lib/importer/package";

type Ctx = { params: Promise<{ id: string }> };

/** Imports hidden tests from a JSON file or a ZIP of matching .in/.out files. */
export const POST = route<Ctx>(async (req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireEditableProblem(user, (await params).id);
  const form = await req.formData().catch(() => null);
  const file = form?.get("file");
  if (!(file instanceof File)) throw new ApiError(400, "no_file", "Choose a .json or .zip file");
  if (file.size > 20 * 1024 * 1024) throw new ApiError(413, "payload_too_large", "File is larger than 20 MB");
  const asSample = form?.get("isSample") === "true";
  let parsed;
  try {
    parsed = parseTestUpload(file.name, new Uint8Array(await file.arrayBuffer()));
  } catch (err) {
    throw new ApiError(400, "invalid_tests", (err as Error).message);
  }
  if (parsed.tests.length > 500) throw new ApiError(400, "too_many_tests", "At most 500 tests per import");
  const problem = await prisma.problem.findUniqueOrThrow({ where: { id: problemId }, select: { mode: true, functionSpec: true } });
  checkTestInputs(problem.functionSpec, problem.mode, parsed.tests);
  const base = await prisma.testCase.count({ where: { problemId } });
  const created = await prisma.testCase.createManyAndReturn({
    data: parsed.tests.map((t, i) => ({
      problemId,
      input: t.input,
      expectedOutput: t.expectedOutput,
      isSample: asSample || Boolean(t.isSample),
      order: base + i,
    })),
  });
  return json({ testCases: created.map(serializeTestCaseForOwner), warnings: parsed.warnings }, 201);
});
