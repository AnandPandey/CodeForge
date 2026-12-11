import "server-only";
import { z } from "zod";
import { prisma } from "@/lib/prisma";
import { Prisma } from "@/app/generated/prisma/client";
import { functionSpecSchema, languageSchema } from "@/lib/validation";
import { validateSigInput, type ProblemSig } from "@/lib/judge/spec";

/** Format of content/built/*.json and of admin JSON dataset imports. */
export const datasetProblemSchema = z.object({
  slug: z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/).max(100),
  title: z.string().min(1).max(200),
  difficulty: z.enum(["EASY", "MEDIUM", "HARD"]),
  topics: z.array(z.string()).max(10).default([]),
  tags: z.array(z.string().max(40)).max(20).default([]),
  statement: z.string().min(1).max(100_000),
  inputFormat: z.string().max(20_000).nullish(),
  outputFormat: z.string().max(20_000).nullish(),
  constraints: z.string().max(20_000).nullish(),
  hints: z.array(z.string().max(2000)).max(10).default([]),
  editorial: z.string().max(50_000).nullish(),
  externalUrl: z.url().nullish(),
  altUrl: z.url().nullish(),
  attribution: z.string().max(500).nullish(),
  leetcodeSlug: z.string().max(100).nullish(),
  mode: z.enum(["FUNCTION", "STDIN_STDOUT"]).default("STDIN_STDOUT"),
  functionSpec: functionSpecSchema.nullish(),
  starterTemplates: z.record(z.string(), z.string()).optional(),
  checker: z.enum(["LINES", "TOKENS", "FLOAT", "ANY_ORDER", "ANY_ORDER_NESTED", "SPECIAL"]).default("LINES"),
  specialJudge: z.string().max(60).nullish(),
  examples: z.array(z.object({ input: z.string(), output: z.string(), explanation: z.string().nullish() })).max(20).default([]),
  timeLimitMs: z.number().int().min(100).max(15_000).default(2000),
  memoryLimitKb: z.number().int().min(16_384).max(1_048_576).default(262_144),
  referenceLanguage: languageSchema.nullish(),
  referenceCode: z.string().max(200_000).nullish(),
  testCases: z.array(z.object({ input: z.string(), expectedOutput: z.string(), isSample: z.boolean().default(false) })).max(500),
});

export const datasetSchema = z.object({ version: z.number().optional(), problems: z.array(datasetProblemSchema).max(2000) });
export type Dataset = z.infer<typeof datasetSchema>;
export type DatasetProblem = z.infer<typeof datasetProblemSchema>;

/**
 * Upserts one curated problem by slug, replacing its topics and (when the
 * dataset provides any) its tests. Existing submissions and progress are kept.
 */
export async function upsertCuratedProblem(
  p: DatasetProblem,
  opts: { order: number; topicIds: Map<string, string> },
): Promise<"created" | "updated"> {
  const unknown = p.topics.filter((t) => !opts.topicIds.has(t));
  if (unknown.length) throw new Error(`${p.slug}: unknown topic(s) ${unknown.join(", ")}`);
  if (p.mode === "FUNCTION") {
    if (!p.functionSpec) throw new Error(`${p.slug}: FUNCTION problems need functionSpec`);
    const bad = p.testCases.map((t) => validateSigInput(p.functionSpec as ProblemSig, t.input)).find(Boolean);
    if (bad) throw new Error(`${p.slug}: ${bad}`);
  }
  const { testCases, topics, slug, functionSpec, starterTemplates, examples, ...fields } = p;
  const data = {
    ...fields,
    examples: examples.map((e) => ({ input: e.input, output: e.output, ...(e.explanation ? { explanation: e.explanation } : {}) })),
    source: "CURATED" as const,
    visibility: "PUBLIC" as const,
    isDraft: false,
    ownerId: null,
    order: opts.order,
    functionSpec: functionSpec ?? Prisma.DbNull,
    starterTemplates: starterTemplates ?? {},
  };
  const existing = await prisma.problem.findUnique({ where: { slug }, select: { id: true } });
  await prisma.$transaction(
    async (tx) => {
      const problem = existing
        ? await tx.problem.update({ where: { id: existing.id }, data })
        : await tx.problem.create({ data: { ...data, slug } });
      await tx.problemTopic.deleteMany({ where: { problemId: problem.id } });
      await tx.problemTopic.createMany({ data: [...new Set(topics)].map((s) => ({ problemId: problem.id, topicId: opts.topicIds.get(s)! })) });
      await tx.testCase.deleteMany({ where: { problemId: problem.id } });
      if (testCases.length) await tx.testCase.createMany({ data: testCases.map((t, i) => ({ ...t, problemId: problem.id, order: i })) });
    },
    { timeout: 120_000 },
  );
  return existing ? "updated" : "created";
}

/** Admin JSON import: upserts each problem as a public curated problem. */
export async function importDataset(dataset: Dataset, opts: { startOrder?: number } = {}) {
  const topics = await prisma.topic.findMany({ select: { id: true, slug: true } });
  const topicIds = new Map(topics.map((t) => [t.slug, t.id]));
  const result = { created: 0, updated: 0, errors: [] as string[] };
  let order = opts.startOrder ?? 0;
  for (const p of dataset.problems) {
    try {
      result[await upsertCuratedProblem(p, { order: ++order, topicIds })]++;
    } catch (err) {
      result.errors.push((err as Error).message);
    }
  }
  return result;
}
