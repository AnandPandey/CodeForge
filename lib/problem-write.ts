import "server-only";
import { z } from "zod";
import { ApiError, slugify, uniqueSlug } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { isAdmin, type Viewer } from "@/lib/access";
import { problemCreateSchema, problemUpdateSchema, testCaseCreateSchema } from "@/lib/validation";
import { validateFunctionInput } from "@/lib/judge/harness";
import type { FunctionSpec } from "@/lib/templates";
import { Prisma } from "@/app/generated/prisma/client";

export const problemCreateWithTests = problemCreateSchema.and(
  z.object({ testCases: z.array(testCaseCreateSchema).max(500).optional() }),
);

type CreateInput = z.infer<typeof problemCreateWithTests>;
type UpdateInput = z.infer<typeof problemUpdateSchema>;

async function topicIds(slugs: string[]) {
  const topics = await prisma.topic.findMany({ where: { slug: { in: slugs } }, select: { id: true, slug: true } });
  const missing = slugs.filter((s) => !topics.some((t) => t.slug === s));
  if (missing.length) throw new ApiError(400, "validation_error", `Unknown topic(s): ${missing.join(", ")}`);
  return topics.map((t) => t.id);
}

function checkPublish(viewer: Viewer, data: { visibility?: string; confirmRights?: boolean }) {
  if (data.visibility === "PUBLIC" && !isAdmin(viewer) && !data.confirmRights) {
    throw new ApiError(
      400,
      "rights_required",
      "Confirm that you have permission to share this content publicly before making it public",
    );
  }
}

/** For FUNCTION problems every test input must be one JSON argument per line. */
export function checkTestInputs(spec: unknown, mode: string, tests: { input: string }[]) {
  if (mode !== "FUNCTION" || !spec) return;
  tests.forEach((t, i) => {
    const err = validateFunctionInput(spec as FunctionSpec, t.input);
    if (err) throw new ApiError(400, "invalid_test_input", `Test ${i + 1}: ${err}`);
  });
}

export async function createProblem(viewer: NonNullable<Viewer>, input: CreateInput) {
  const { slug, testCases, functionSpec, topics, confirmRights, source, ...data } = input;
  checkPublish(viewer, { visibility: data.visibility, confirmRights });
  const finalSource = source === "CURATED" && isAdmin(viewer) ? "CURATED" : "CUSTOM";
  if (data.contestId) {
    const contest = await prisma.contest.findUnique({ where: { id: data.contestId }, select: { ownerId: true } });
    if (!contest || (contest.ownerId !== viewer.id && !isAdmin(viewer))) {
      throw new ApiError(403, "forbidden", "You cannot add problems to this contest");
    }
  }
  checkTestInputs(functionSpec, data.mode ?? "STDIN_STDOUT", testCases ?? []);
  const finalSlug = await uniqueSlug(slug ?? slugify(data.title), async (s) =>
    Boolean(await prisma.problem.findUnique({ where: { slug: s }, select: { id: true } })),
  );
  const ids = topics?.length ? await topicIds(topics) : [];
  return prisma.problem.create({
    data: {
      ...data,
      slug: finalSlug,
      source: finalSource,
      ownerId: finalSource === "CURATED" ? null : viewer.id,
      visibility: data.visibility ?? (finalSource === "CURATED" ? "PUBLIC" : "PRIVATE"),
      functionSpec: functionSpec ?? Prisma.DbNull,
      topics: ids.length ? { create: ids.map((topicId) => ({ topicId })) } : undefined,
      testCases: testCases?.length
        ? { create: testCases.map((tc, i) => ({ ...tc, order: tc.order ?? i })) }
        : undefined,
    },
    select: { id: true, slug: true, title: true },
  });
}

export async function updateProblem(viewer: NonNullable<Viewer>, problemId: string, input: UpdateInput) {
  const existing = await prisma.problem.findUniqueOrThrow({
    where: { id: problemId },
    select: { mode: true, functionSpec: true, source: true },
  });
  const { functionSpec, topics, confirmRights, slug, source, contestId, ...data } = input;
  void source; // source cannot change after creation
  checkPublish(viewer, { visibility: data.visibility, confirmRights });
  const mode = data.mode ?? existing.mode;
  const spec = functionSpec !== undefined ? functionSpec : existing.functionSpec;
  if (mode === "FUNCTION" && spec == null) {
    throw new ApiError(400, "validation_error", "FUNCTION mode problems require a functionSpec");
  }
  if (contestId) {
    const contest = await prisma.contest.findUnique({ where: { id: contestId }, select: { ownerId: true } });
    if (!contest || (contest.ownerId !== viewer.id && !isAdmin(viewer))) {
      throw new ApiError(403, "forbidden", "You cannot move problems into this contest");
    }
  }
  const ids = topics ? await topicIds(topics) : null;
  return prisma.$transaction(async (tx) => {
    if (ids) {
      await tx.problemTopic.deleteMany({ where: { problemId } });
      if (ids.length) await tx.problemTopic.createMany({ data: ids.map((topicId) => ({ topicId, problemId })) });
    }
    return tx.problem.update({
      where: { id: problemId },
      data: {
        ...data,
        ...(slug ? { slug } : {}),
        ...(contestId !== undefined ? { contestId } : {}),
        functionSpec: functionSpec === undefined ? undefined : functionSpec === null ? Prisma.DbNull : functionSpec,
      },
      select: { id: true, slug: true, title: true },
    });
  });
}
