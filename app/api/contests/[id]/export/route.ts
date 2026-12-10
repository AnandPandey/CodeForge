import { route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireEditableContest } from "@/lib/access";

type Ctx = { params: Promise<{ id: string }> };

/**
 * Exports a contest as a JSON package (metadata + problems + all tests).
 * Owner/admin only, because it includes hidden tests.
 */
export const GET = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const contest = await requireEditableContest(user, (await params).id);
  const problems = await prisma.problem.findMany({
    where: { contestId: contest.id },
    orderBy: [{ order: "asc" }, { createdAt: "asc" }],
    include: { testCases: { orderBy: [{ isSample: "desc" }, { order: "asc" }] } },
  });
  const pkg = {
    format: "codeforge-contest",
    version: 1,
    contest: {
      title: contest.title,
      university: contest.university,
      year: contest.year,
      round: contest.round,
      description: contest.description,
      startTime: contest.startTime,
      endTime: contest.endTime,
    },
    problems: problems.map((p) => ({
      label: p.label,
      title: p.title,
      difficulty: p.difficulty,
      mode: p.mode,
      tags: p.tags,
      statement: p.statement,
      inputFormat: p.inputFormat,
      outputFormat: p.outputFormat,
      constraints: p.constraints,
      hints: p.hints,
      examples: p.examples,
      functionSpec: p.functionSpec,
      starterTemplates: p.starterTemplates,
      checker: p.checker,
      timeLimitMs: p.timeLimitMs,
      memoryLimitKb: p.memoryLimitKb,
      referenceLanguage: p.referenceLanguage,
      referenceCode: p.referenceCode,
      testCases: p.testCases.map((t) => ({ input: t.input, expectedOutput: t.expectedOutput, isSample: t.isSample })),
    })),
  };
  return new Response(JSON.stringify(pkg, null, 2), {
    headers: {
      "content-type": "application/json",
      "content-disposition": `attachment; filename="${contest.slug}.codeforge.json"`,
    },
  });
});
