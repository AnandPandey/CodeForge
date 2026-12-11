import { z } from "zod";
import { ApiError, json, parseBody, route, slugify } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireAdmin } from "@/lib/auth";

const schema = z.object({
  companies: z
    .array(z.object({ name: z.string().trim().min(1).max(80), problems: z.array(z.string().max(120)).max(2000) }))
    .min(1)
    .max(500),
  /** Remove existing tags for the listed companies before adding. */
  replace: z.boolean().optional(),
});

/**
 * Admin: import company -> problem tags. CodeForge bundles no company data
 * (LeetCode's company tags are proprietary): admins import data they are
 * entitled to use. Problems are matched by slug or LeetCode slug.
 */
export const POST = route(async (req) => {
  await requireAdmin();
  const { companies, replace } = await parseBody(req, schema);
  const all = await prisma.problem.findMany({ where: { source: "CURATED" }, select: { id: true, slug: true, leetcodeSlug: true } });
  const byKey = new Map<string, string>();
  for (const p of all) {
    byKey.set(p.slug, p.id);
    if (p.leetcodeSlug) byKey.set(p.leetcodeSlug, p.id);
  }
  const unknown = new Set<string>();
  let tagged = 0;
  for (const c of companies) {
    const slug = slugify(c.name);
    const ids = [...new Set(c.problems.flatMap((s) => (byKey.has(s) ? [byKey.get(s)!] : (unknown.add(s), []))))];
    const company = await prisma.company.upsert({ where: { slug }, create: { slug, name: c.name }, update: { name: c.name } });
    await prisma.$transaction([
      ...(replace ? [prisma.problemCompany.deleteMany({ where: { companyId: company.id } })] : []),
      prisma.problemCompany.createMany({ data: ids.map((problemId) => ({ problemId, companyId: company.id })), skipDuplicates: true }),
    ]);
    tagged += ids.length;
  }
  if (!tagged && unknown.size) throw new ApiError(400, "unknown_problems", `No listed problem exists in the catalog (e.g. ${[...unknown].slice(0, 5).join(", ")})`);
  return json({ companies: companies.length, tagged, unknown: [...unknown].slice(0, 50) });
});
