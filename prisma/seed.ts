/**
 * Seeds roadmap topics, the problem catalog, judged problem content and
 * collections. Idempotent: safe to run repeatedly. Creates no users and no
 * fake progress.
 *   npm run db:seed
 *
 * - Catalog (content/catalog.ts): one Problem per real problem from NeetCode's
 *   MIT-licensed list, keyed by LeetCode slug. Titles, difficulty and list
 *   membership come from that dataset, never guessed.
 * - Judged content (content/built/*.json, produced by scripts/build-content.ts)
 *   is merged into the matching catalog problem; problems without it are
 *   reference entries (link out + self-reported progress).
 * - Collections link problems by membership, so a problem in both Blind 75
 *   and NeetCode 150 is still a single row.
 */
import "dotenv/config";
import { readFileSync, readdirSync } from "node:fs";
import { PrismaPg } from "@prisma/adapter-pg";
import { PrismaClient } from "../app/generated/prisma/client";
import { TOPICS } from "../content/topics";
import { DATASET_ATTRIBUTION, DATASET_URL, leetcodeUrl, loadCatalog, referenceStatement } from "../content/catalog";
import { PLANS } from "../content/plans";

const prisma = new PrismaClient({ adapter: new PrismaPg({ connectionString: process.env.DATABASE_URL! }) });

async function main() {
  console.log("Seeding topics...");
  for (const [order, t] of TOPICS.entries()) {
    await prisma.topic.upsert({
      where: { slug: t.slug },
      create: { ...t, prerequisites: [...t.prerequisites], order },
      update: { name: t.name, description: t.description, prerequisites: [...t.prerequisites], order },
    });
  }
  const topicIds = new Map((await prisma.topic.findMany({ select: { id: true, slug: true } })).map((t) => [t.slug, t.id]));

  const { datasetSchema, upsertCuratedProblem } = await import("../lib/dataset");
  type Built = ReturnType<typeof datasetSchema.parse>["problems"][number];
  const built = new Map<string, Built>();
  for (const f of readdirSync("content/built").filter((x) => x.endsWith(".json")).sort()) {
    for (const p of datasetSchema.parse(JSON.parse(readFileSync(`content/built/${f}`, "utf8"))).problems) built.set(p.slug, p);
  }

  console.log("Seeding catalog...");
  const catalog = loadCatalog();
  const catalogSlugs = new Set(catalog.map((e) => e.slug));
  let judged = 0;
  for (const e of catalog) {
    const content = built.get(e.slug);
    const base = {
      slug: e.slug,
      leetcodeSlug: e.slug,
      title: e.title,
      difficulty: e.difficulty,
      externalUrl: leetcodeUrl(e.slug),
      altUrl: e.premium ? e.freeLink : null,
      attribution: `${content ? "Statement written for CodeForge. " : ""}${DATASET_ATTRIBUTION}`,
    };
    if (content) {
      if (content.difficulty !== e.difficulty) throw new Error(`${e.slug}: built difficulty ${content.difficulty} != catalog ${e.difficulty}`);
      judged++;
      await upsertCuratedProblem(
        { ...content, ...base, topics: [e.topic, ...content.topics.filter((t) => t !== e.topic)] },
        { order: e.order, topicIds },
      );
    } else {
      await upsertCuratedProblem(
        {
          ...base,
          topics: [e.topic],
          tags: [],
          statement: referenceStatement(e),
          hints: [],
          mode: "STDIN_STDOUT",
          checker: "LINES",
          examples: [],
          timeLimitMs: 2000,
          memoryLimitKb: 262144,
          testCases: [],
        },
        { order: e.order, topicIds },
      );
    }
  }
  console.log(`  ${catalog.length} catalog problems (${judged} judged on CodeForge)`);

  console.log("Seeding CodeForge originals...");
  const originals = [...built.values()].filter((p) => !catalogSlugs.has(p.slug));
  for (const [i, p] of originals.entries()) {
    await upsertCuratedProblem({ ...p, attribution: "Original CodeForge problem." }, { order: 10_000 + i, topicIds });
  }
  console.log(`  ${originals.length} originals`);

  // Retire curated problems that are no longer part of the content (originals superseded by
  // the catalog version of the same problem), so every real problem exists only once.
  const keep = [...catalogSlugs, ...originals.map((p) => p.slug)];
  const stale = await prisma.problem.findMany({ where: { source: "CURATED", slug: { notIn: keep } }, select: { id: true, slug: true } });
  if (stale.length) {
    await prisma.problem.deleteMany({ where: { id: { in: stale.map((p) => p.id) } } });
    console.log(`  retired ${stale.length} superseded curated problem(s)`);
  }

  console.log("Seeding collections...");
  const problemIds = new Map(
    (await prisma.problem.findMany({ where: { source: "CURATED" }, select: { id: true, slug: true } })).map((p) => [p.slug, p.id]),
  );
  type ListDef = { slug: string; name: string; description: string; items: { slug: string; section: string }[]; fromDataset: boolean; adminManaged?: boolean };
  const lists: ListDef[] = [
    {
      slug: "blind-75",
      name: "Blind 75",
      description: "The well-known 75-problem interview list. Membership and difficulty come from NeetCode's public dataset.",
      items: catalog.filter((e) => e.blind75).map((e) => ({ slug: e.slug, section: e.pattern })),
      fromDataset: true,
    },
    {
      slug: "neetcode-150",
      name: "NeetCode 150",
      description: "Blind 75 plus 75 more problems, grouped by pattern. Every problem in this list is judged on CodeForge with hidden tests.",
      items: catalog.filter((e) => e.neetcode150).map((e) => ({ slug: e.slug, section: e.pattern })),
      fromDataset: true,
    },
    {
      slug: "neetcode-all",
      name: "NeetCode Practice List",
      description:
        "Every DSA problem on NeetCode's public practice list, grouped by pattern. Problems without CodeForge tests link to the original and can be marked solved by hand.",
      items: catalog.map((e) => ({ slug: e.slug, section: e.pattern })),
      fromDataset: true,
    },
    {
      slug: "neetcode-250",
      name: "NeetCode 250",
      description:
        "NeetCode 250 membership is not part of NeetCode's MIT-licensed dataset, so it is not bundled. An admin can import a list they are allowed to use from the Admin page.",
      items: [],
      fromDataset: false,
      adminManaged: true,
    },
    {
      slug: "codeforge-originals",
      name: "CodeForge Originals",
      description: "Problems written for CodeForge that are not part of the NeetCode lists.",
      items: originals.map((p) => ({ slug: p.slug, section: "Originals" })),
      fromDataset: false,
    },
  ];
  for (const [order, c] of lists.entries()) {
    const col = await prisma.collection.upsert({
      where: { slug: c.slug },
      create: {
        slug: c.slug,
        name: c.name,
        description: c.description,
        kind: "LIST",
        order,
        attribution: c.fromDataset ? DATASET_ATTRIBUTION : null,
        sourceUrl: c.fromDataset ? DATASET_URL : null,
      },
      update: { name: c.name, description: c.description, order },
    });
    if (c.adminManaged) continue;
    await prisma.collectionProblem.deleteMany({ where: { collectionId: col.id } });
    await prisma.collectionProblem.createMany({
      data: c.items.map((it, i) => ({ collectionId: col.id, problemId: problemIds.get(it.slug)!, order: i, section: it.section })),
    });
    console.log(`  ${c.slug}: ${c.items.length} problems`);
  }
  for (const [i, plan] of PLANS.entries()) {
    const missing = plan.items.filter((it) => !problemIds.has(it.slug));
    if (missing.length) throw new Error(`Plan ${plan.slug}: unknown problems ${missing.map((m) => m.slug).join(", ")}`);
    const col = await prisma.collection.upsert({
      where: { slug: plan.slug },
      create: { slug: plan.slug, name: plan.name, description: plan.description, kind: "PLAN", order: 100 + i },
      update: { name: plan.name, description: plan.description, kind: "PLAN", order: 100 + i },
    });
    await prisma.collectionProblem.deleteMany({ where: { collectionId: col.id } });
    await prisma.collectionProblem.createMany({
      data: plan.items.map((it, j) => ({ collectionId: col.id, problemId: problemIds.get(it.slug)!, order: j, section: it.section })),
    });
    console.log(`  ${plan.slug}: ${plan.items.length} problems`);
  }
}

main()
  .then(() => prisma.$disconnect())
  .catch(async (err) => {
    console.error(err);
    await prisma.$disconnect();
    process.exit(1);
  });
