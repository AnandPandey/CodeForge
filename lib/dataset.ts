import "server-only";
import { z } from "zod";
import { prisma } from "@/lib/prisma";
import { Prisma } from "@/app/generated/prisma/client";
import { functionSpecSchema, languageSchema } from "@/lib/validation";
import { validateFunctionInput } from "@/lib/judge/harness";
import type { FunctionSpec } from "@/lib/templates";

/** Format of content/problems.json and of admin JSON dataset imports. */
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
  attribution: z.string().max(500).nullish(),
  mode: z.enum(["FUNCTION", "STDIN_STDOUT"]).default("STDIN_STDOUT"),
  functionSpec: functionSpecSchema.nullish(),
  starterTemplates: z.record(z.string(), z.string()).optional(),
  checker: z.enum(["LINES", "TOKENS", "FLOAT"]).default("LINES"),
  examples: z.array(z.object({ input: z.string(), output: z.string(), explanation: z.string().optional() })).max(20).default([]),
  timeLimitMs: z.number().int().min(100).max(15_000).default(2000),
  memoryLimitKb: z.number().int().min(16_384).max(1_048_576).default(262_144),
  referenceLanguage: languageSchema.nullish(),
  referenceCode: z.string().max(200_000).nullish(),
  testCases: z.array(z.object({ input: z.string(), expectedOutput: z.string(), isSample: z.boolean().default(false) })).max(500),
});

export const datasetSchema = z.object({ version: z.literal(1).optional(), problems: z.array(datasetProblemSchema).max(2000) });
export type Dataset = z.infer<typeof datasetSchema>;

/**
 * Upserts curated problems by slug (re-importing replaces their tests). Existing
 * submissions and progress for an updated problem are kept.
 */
export async function importDataset(dataset: Dataset, opts: { startOrder?: number } = {}) {
  const topics = await prisma.topic.findMany({ select: { id: true, slug: true } });
  const topicId = new Map(topics.map((t) => [t.slug, t.id]));
  const result = { created: 0, updated: 0, errors: [] as string[] };
  let order = opts.startOrder ?? 0;
  for (const p of dataset.problems) {
    order++;
    const unknown = p.topics.filter((t) => !topicId.has(t));
    if (unknown.length) {
      result.errors.push(`${p.slug}: unknown topic(s) ${unknown.join(", ")}`);
      continue;
    }
    if (p.mode === "FUNCTION") {
      if (!p.functionSpec) {
        result.errors.push(`${p.slug}: FUNCTION problems need functionSpec`);
        continue;
      }
      const bad = p.testCases.map((t) => validateFunctionInput(p.functionSpec as FunctionSpec, t.input)).find(Boolean);
      if (bad) {
        result.errors.push(`${p.slug}: ${bad}`);
        continue;
      }
    }
    const { testCases, topics: topicSlugs, slug, functionSpec, starterTemplates, ...fields } = p;
    const data = {
      ...fields,
      source: "CURATED" as const,
      visibility: "PUBLIC" as const,
      isDraft: false,
      ownerId: null,
      order,
      functionSpec: functionSpec ?? Prisma.DbNull,
      starterTemplates: starterTemplates ?? {},
    };
    const existing = await prisma.problem.findUnique({ where: { slug }, select: { id: true } });
    await prisma.$transaction(async (tx) => {
      const problem = existing
        ? await tx.problem.update({ where: { id: existing.id }, data })
        : await tx.problem.create({ data: { ...data, slug } });
      await tx.problemTopic.deleteMany({ where: { problemId: problem.id } });
      await tx.problemTopic.createMany({ data: topicSlugs.map((s) => ({ problemId: problem.id, topicId: topicId.get(s)! })) });
      await tx.testCase.deleteMany({ where: { problemId: problem.id } });
      await tx.testCase.createMany({ data: testCases.map((t, i) => ({ ...t, problemId: problem.id, order: i })) });
    }, { timeout: 60_000 });
    if (existing) result.updated++;
    else result.created++;
  }
  return result;
}
