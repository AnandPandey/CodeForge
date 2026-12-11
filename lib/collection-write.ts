import "server-only";
import { z } from "zod";
import { ApiError } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { visibleProblemWhere, type Viewer } from "@/lib/access";

export const collectionSchema = z.object({
  slug: z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/).max(80),
  name: z.string().trim().min(1).max(120),
  description: z.string().trim().min(1).max(2000),
  kind: z.enum(["LIST", "PLAN"]).default("PLAN"),
  /** Platform collections (admin) are public; user collections are private to their owner. */
  platform: z.boolean().optional(),
  attribution: z.string().trim().max(500).nullish(),
  sourceUrl: z.url().max(500).nullish(),
  /** Problem slugs (catalog/LeetCode slugs or CodeForge slugs) of problems that already exist. */
  items: z.array(z.object({ problem: z.string().max(120), section: z.string().trim().max(80).optional() })).min(1).max(1000),
});

/**
 * Creates or replaces a collection's membership. Only existing, visible problems
 * can be members: nothing is invented, and a problem stays a single record.
 */
export async function saveCollection(user: NonNullable<Viewer>, body: z.infer<typeof collectionSchema>) {
  const owner = body.platform ? null : user.id;
  const existing = await prisma.collection.findUnique({ where: { slug: body.slug } });
  if (existing && existing.ownerId !== owner) throw new ApiError(409, "conflict", "A collection with this slug already exists");
  const slugs = [...new Set(body.items.map((i) => i.problem))];
  const problems = await prisma.problem.findMany({
    where: { AND: [{ OR: [{ slug: { in: slugs } }, { leetcodeSlug: { in: slugs } }] }, visibleProblemWhere(user)] },
    select: { id: true, slug: true, leetcodeSlug: true },
  });
  const byKey = new Map<string, string>();
  for (const p of problems) {
    byKey.set(p.slug, p.id);
    if (p.leetcodeSlug) byKey.set(p.leetcodeSlug, p.id);
  }
  const missing = slugs.filter((s) => !byKey.has(s));
  if (missing.length) {
    throw new ApiError(400, "unknown_problems", `${missing.length} problem(s) not in the catalog: ${missing.slice(0, 8).join(", ")}${missing.length > 8 ? "…" : ""}`);
  }
  const seen = new Set<string>();
  const rows = body.items.flatMap((it, order) => {
    const problemId = byKey.get(it.problem)!;
    if (seen.has(problemId)) return [];
    seen.add(problemId);
    return [{ problemId, order, section: it.section ?? null }];
  });
  return prisma.$transaction(async (tx) => {
    const col = await tx.collection.upsert({
      where: { slug: body.slug },
      create: {
        slug: body.slug,
        name: body.name,
        description: body.description,
        kind: body.kind,
        ownerId: owner,
        visibility: owner ? "PRIVATE" : "PUBLIC",
        attribution: body.attribution ?? null,
        sourceUrl: body.sourceUrl ?? null,
        order: owner ? 1000 : 200,
      },
      update: { name: body.name, description: body.description, kind: body.kind, attribution: body.attribution ?? null, sourceUrl: body.sourceUrl ?? null },
    });
    await tx.collectionProblem.deleteMany({ where: { collectionId: col.id } });
    await tx.collectionProblem.createMany({ data: rows.map((r) => ({ ...r, collectionId: col.id })) });
    return { slug: col.slug, count: rows.length };
  });
}
