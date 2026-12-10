import { z } from "zod";
import { ApiError, json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireAdmin, requireUser } from "@/lib/auth";

const planSchema = z.object({
  slug: z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/).max(80),
  name: z.string().trim().min(1).max(120),
  description: z.string().trim().min(1).max(2000),
  /** Platform plans (admin) are public; user plans are private to their owner. */
  platform: z.boolean().optional(),
  items: z
    .array(
      z.object({
        section: z.string().trim().min(1).max(80),
        problem: z.string().max(100).optional(),
        title: z.string().max(200).optional(),
        difficulty: z.enum(["EASY", "MEDIUM", "HARD"]).optional(),
        url: z.url().max(500).optional(),
      }),
    )
    .min(1)
    .max(500),
});

/**
 * Creates or replaces a study plan. Admins create public platform plans; any
 * signed-in user can create private custom plans from problems they can see.
 */
export const POST = route(async (req) => {
  const body = await parseBody(req, planSchema);
  const user = body.platform ? await requireAdmin() : await requireUser();
  const existing = await prisma.studyPlan.findUnique({ where: { slug: body.slug } });
  if (existing && existing.ownerId !== (body.platform ? null : user.id) && user.role !== "ADMIN") {
    throw new ApiError(409, "conflict", "A plan with this slug already exists");
  }
  const slugs = body.items.flatMap((i) => (i.problem ? [i.problem] : []));
  const problems = await prisma.problem.findMany({
    where: {
      slug: { in: slugs },
      ...(user.role === "ADMIN" ? {} : { OR: [{ visibility: "PUBLIC", isDraft: false }, { ownerId: user.id }] }),
    },
    select: { id: true, slug: true, title: true, difficulty: true },
  });
  const bySlug = new Map(problems.map((p) => [p.slug, p]));
  const missing = slugs.filter((s) => !bySlug.has(s));
  if (missing.length) throw new ApiError(400, "unknown_problems", `Unknown problem(s): ${missing.slice(0, 5).join(", ")}`);
  const items = body.items.map((it, order) => {
    const p = it.problem ? bySlug.get(it.problem) : undefined;
    if (!p && (!it.title || !it.difficulty)) throw new ApiError(400, "validation_error", `Item ${order + 1} needs a problem slug or title + difficulty`);
    return { order, section: it.section, problemId: p?.id ?? null, title: it.title ?? p!.title, difficulty: it.difficulty ?? p!.difficulty, externalUrl: it.url ?? null };
  });
  const plan = await prisma.$transaction(async (tx) => {
    const saved = await tx.studyPlan.upsert({
      where: { slug: body.slug },
      create: { slug: body.slug, name: body.name, description: body.description, ownerId: body.platform ? null : user.id, visibility: body.platform ? "PUBLIC" : "PRIVATE", order: 100 },
      update: { name: body.name, description: body.description },
    });
    await tx.studyPlanItem.deleteMany({ where: { planId: saved.id } });
    await tx.studyPlanItem.createMany({ data: items.map((i) => ({ ...i, planId: saved.id })) });
    return saved;
  });
  return json({ plan }, 201);
});
