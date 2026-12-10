import { z } from "zod";
import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireEditableProblem } from "@/lib/access";
import { validateWithReference } from "@/lib/judge/run";
import { rateLimit } from "@/lib/rate-limit";

type Ctx = { params: Promise<{ id: string }> };

const body = z.object({
  /** Overwrite expected outputs that differ with the reference solution's output. */
  apply: z.boolean().optional(),
});

/**
 * Runs the owner's reference solution (in the same sandbox as any user code) on
 * every test case and reports mismatches; optionally rewrites expected outputs.
 */
export const POST = route<Ctx>(async (req, { params }) => {
  const user = await requireUser();
  rateLimit(`validate:${user.id}`, 6, 60_000);
  const { id } = await requireEditableProblem(user, (await params).id);
  const { apply } = await parseBody(req, body);
  const result = await validateWithReference(id);
  let updated = 0;
  if (apply && !result.compileError) {
    const fixes = result.tests.filter((t) => !t.matches && t.status === "WRONG_ANSWER" && t.referenceOutput !== null);
    await prisma.$transaction(
      fixes.map((t) => prisma.testCase.update({ where: { id: t.testCaseId }, data: { expectedOutput: t.referenceOutput! } })),
    );
    updated = fixes.length;
  }
  return json({ ...result, updated });
});
