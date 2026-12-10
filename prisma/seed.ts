/**
 * Seeds roadmap topics, the curated problem set (content/problems.json) and
 * study plans. Idempotent: safe to run repeatedly. Creates no users and no
 * fake progress.
 *   npm run db:seed
 */
import "dotenv/config";
import { readFileSync } from "node:fs";
import { PrismaPg } from "@prisma/adapter-pg";
import { PrismaClient } from "../app/generated/prisma/client";
import { TOPICS } from "../content/topics";
import { PLANS } from "../content/plans";

const prisma = new PrismaClient({ adapter: new PrismaPg({ connectionString: process.env.DATABASE_URL! }) });

async function main() {
  console.log("Seeding topics…");
  for (const [order, t] of TOPICS.entries()) {
    await prisma.topic.upsert({
      where: { slug: t.slug },
      create: { ...t, prerequisites: [...t.prerequisites], order },
      update: { name: t.name, description: t.description, prerequisites: [...t.prerequisites], order },
    });
  }

  console.log("Seeding curated problems…");
  // Import lazily: lib/dataset imports "server-only", which is fine under tsx.
  const { importDataset, datasetSchema } = await import("../lib/dataset");
  const dataset = datasetSchema.parse(JSON.parse(readFileSync("content/problems.json", "utf8")));
  // Order problems along the roadmap.
  const topicOrder = new Map<string, number>(TOPICS.map((t, i) => [t.slug, i]));
  dataset.problems.sort((a, b) => (topicOrder.get(a.topics[0]) ?? 99) - (topicOrder.get(b.topics[0]) ?? 99));
  const res = await importDataset(dataset);
  console.log(`  problems: ${res.created} created, ${res.updated} updated`);
  if (res.errors.length) console.warn("  errors:", res.errors);

  console.log("Seeding study plans…");
  const problems = await prisma.problem.findMany({
    where: { source: "CURATED" },
    select: { id: true, slug: true, title: true, difficulty: true, order: true, topics: { select: { topic: { select: { slug: true, name: true } } } } },
    orderBy: { order: "asc" },
  });
  const bySlug = new Map(problems.map((p) => [p.slug, p]));
  for (const [planOrder, plan] of PLANS.entries()) {
    const items =
      plan.items === "ALL_LOCAL"
        ? problems.map((p) => ({ section: p.topics[0]?.topic.name ?? "Other", local: p.slug }))
        : plan.items;
    const saved = await prisma.studyPlan.upsert({
      where: { slug: plan.slug },
      create: { slug: plan.slug, name: plan.name, description: plan.description, order: planOrder },
      update: { name: plan.name, description: plan.description, order: planOrder },
    });
    await prisma.studyPlanItem.deleteMany({ where: { planId: saved.id } });
    await prisma.studyPlanItem.createMany({
      data: items.map((it, order) => {
        const local = "local" in it && it.local ? bySlug.get(it.local) : undefined;
        const ext = it as { title?: string; difficulty?: "EASY" | "MEDIUM" | "HARD"; url?: string };
        if ("local" in it && it.local && !local) throw new Error(`Plan ${plan.slug}: unknown problem ${it.local}`);
        return {
          planId: saved.id,
          order,
          section: it.section,
          problemId: local?.id ?? null,
          title: ext.title ?? local!.title,
          difficulty: ext.difficulty ?? local!.difficulty,
          externalUrl: ext.url ?? null,
        };
      }),
    });
    console.log(`  ${plan.slug}: ${items.length} items`);
  }
}

main()
  .then(() => prisma.$disconnect())
  .catch(async (err) => {
    console.error(err);
    await prisma.$disconnect();
    process.exit(1);
  });
