import { z } from "zod";
import { ApiError, json, route, slugify, uniqueSlug } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { checkTestInputs } from "@/lib/problem-write";
import { functionSpecSchema, languageSchema } from "@/lib/validation";
import { Prisma } from "@/app/generated/prisma/client";

const pkgSchema = z.object({
  format: z.literal("codeforge-contest"),
  version: z.literal(1),
  contest: z.object({
    title: z.string().min(1).max(200),
    university: z.string().max(200).nullish(),
    year: z.number().int().min(1950).max(2100).nullish(),
    round: z.string().max(100).nullish(),
    description: z.string().max(20_000).nullish(),
    startTime: z.coerce.date().nullish(),
    endTime: z.coerce.date().nullish(),
  }),
  problems: z
    .array(
      z.object({
        label: z.string().max(10).nullish(),
        title: z.string().min(1).max(200),
        difficulty: z.enum(["EASY", "MEDIUM", "HARD"]),
        mode: z.enum(["FUNCTION", "STDIN_STDOUT"]),
        tags: z.array(z.string().max(40)).max(20).default([]),
        statement: z.string().min(1).max(100_000),
        inputFormat: z.string().max(20_000).nullish(),
        outputFormat: z.string().max(20_000).nullish(),
        constraints: z.string().max(20_000).nullish(),
        hints: z.array(z.string().max(2000)).max(10).default([]),
        examples: z.array(z.object({ input: z.string(), output: z.string(), explanation: z.string().optional() })).max(20).default([]),
        functionSpec: functionSpecSchema.nullish(),
        starterTemplates: z.record(z.string(), z.string()).default({}),
        checker: z.enum(["LINES", "TOKENS", "FLOAT"]).default("LINES"),
        timeLimitMs: z.number().int().min(100).max(15_000),
        memoryLimitKb: z.number().int().min(16_384).max(1_048_576),
        referenceLanguage: languageSchema.nullish(),
        referenceCode: z.string().max(200_000).nullish(),
        testCases: z.array(z.object({ input: z.string(), expectedOutput: z.string(), isSample: z.boolean() })).max(500),
      }),
    )
    .max(50),
});

/** Imports a contest package exported by /api/contests/[id]/export as a new private contest. */
export const POST = route(async (req) => {
  const user = await requireUser();
  const form = await req.formData().catch(() => null);
  const file = form?.get("file");
  if (!(file instanceof File)) throw new ApiError(400, "no_file", "Choose a .json contest package");
  if (file.size > 40 * 1024 * 1024) throw new ApiError(413, "payload_too_large", "Package is larger than 40 MB");
  let raw: unknown;
  try {
    raw = JSON.parse(await file.text());
  } catch {
    throw new ApiError(400, "invalid_json", "Package is not valid JSON");
  }
  const parsed = pkgSchema.safeParse(raw);
  if (!parsed.success) {
    const i = parsed.error.issues[0];
    throw new ApiError(400, "invalid_package", `Invalid package at ${i.path.join(".")}: ${i.message}`);
  }
  const pkg = parsed.data;
  for (const p of pkg.problems) checkTestInputs(p.functionSpec, p.mode, p.testCases);
  const slugTaken = async (s: string) => Boolean(await prisma.contest.findUnique({ where: { slug: s }, select: { id: true } }));
  const contestSlug = await uniqueSlug(slugify(pkg.contest.title), slugTaken);
  const problemSlugs: string[] = [];
  for (const p of pkg.problems) {
    problemSlugs.push(
      await uniqueSlug(slugify(`${pkg.contest.title} ${p.label ?? ""} ${p.title}`), async (s) =>
        problemSlugs.includes(s) || Boolean(await prisma.problem.findUnique({ where: { slug: s }, select: { id: true } })),
      ),
    );
  }
  const contest = await prisma.$transaction(async (tx) => {
    const c = await tx.contest.create({ data: { ...pkg.contest, slug: contestSlug, ownerId: user.id, visibility: "PRIVATE" } });
    for (const [i, p] of pkg.problems.entries()) {
      const { testCases, functionSpec, ...fields } = p;
      await tx.problem.create({
        data: {
          ...fields,
          slug: problemSlugs[i],
          order: i,
          contestId: c.id,
          ownerId: user.id,
          source: "CUSTOM",
          visibility: "PRIVATE",
          functionSpec: functionSpec ?? Prisma.DbNull,
          testCases: { create: testCases.map((t, order) => ({ ...t, order })) },
        },
      });
    }
    return c;
  }, { timeout: 60_000 });
  return json({ contest: { id: contest.id, slug: contest.slug } }, 201);
});
