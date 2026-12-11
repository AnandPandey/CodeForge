import { describe, expect, it } from "vitest";
import { loadCatalog, PATTERN_TOPICS, referenceStatement } from "@/content/catalog";
import { TOPICS } from "@/content/topics";
import { readFileSync } from "node:fs";
import { PLANS, PLAN_META } from "@/content/plans";

const catalog = loadCatalog();

describe("problem catalog (NeetCode dataset)", () => {
  it("has one entry per problem with unique slugs", () => {
    expect(new Set(catalog.map((e) => e.slug)).size).toBe(catalog.length);
    expect(catalog.length).toBeGreaterThanOrEqual(400);
  });
  it("matches the published list sizes", () => {
    expect(catalog.filter((e) => e.blind75)).toHaveLength(75);
    expect(catalog.filter((e) => e.neetcode150)).toHaveLength(150);
  });
  it("Blind 75 is a subset of NeetCode 150, and every problem is in one list entry", () => {
    expect(catalog.filter((e) => e.blind75 && !e.neetcode150).map((e) => e.slug)).toEqual([]);
  });
  it("maps every pattern to an existing roadmap topic", () => {
    const topics = new Set<string>(TOPICS.map((t) => t.slug));
    for (const t of Object.values(PATTERN_TOPICS)) expect(topics.has(t)).toBe(true);
    expect(catalog.every((e) => topics.has(e.topic))).toBe(true);
  });
  it("keeps NeetCode's difficulty verbatim (calibrated, not guessed)", () => {
    const by = new Map(catalog.map((e) => [e.slug, e.difficulty]));
    expect(by.get("two-sum")).toBe("EASY");
    expect(by.get("merge-k-sorted-lists")).toBe("HARD");
    expect(by.get("trapping-rain-water")).toBe("HARD");
    expect(by.get("3sum")).toBe("MEDIUM");
    expect(by.get("valid-parentheses")).toBe("EASY");
  });
  it("flags premium problems and offers a free alternative", () => {
    const premium = catalog.filter((e) => e.premium);
    expect(premium.length).toBeGreaterThan(0);
    expect(premium.find((e) => e.slug === "meeting-rooms")?.freeLink).toContain("lintcode");
  });
  it("reference statements point to the original and never pretend to be judged", () => {
    const s = referenceStatement(catalog[0]);
    expect(s).toMatch(/cannot be run or judged/);
  });
});

const judged: { slug: string; difficulty: string; origin: string }[] = JSON.parse(readFileSync("content/judged-index.json", "utf8"));

describe("study plans", () => {
  const known = new Set([...catalog.map((e) => e.slug), ...judged.map((j) => j.slug)]);
  it("only reference problems that exist in the catalog or the judged originals", () => {
    for (const plan of PLANS) for (const it of plan.items) expect(known.has(it.slug), `${plan.slug}: ${it.slug}`).toBe(true);
  });
  it("list each problem once per plan and are big enough to be worth following", () => {
    for (const plan of PLANS) {
      const slugs = plan.items.map((i) => i.slug);
      expect(new Set(slugs).size, `${plan.slug} has duplicates`).toBe(slugs.length);
      expect(slugs.length, plan.slug).toBeGreaterThanOrEqual(15);
    }
  });
  it("have presentation info (level, duration) and unique slugs", () => {
    expect(new Set(PLANS.map((p) => p.slug)).size).toBe(PLANS.length);
    for (const plan of PLANS) expect(PLAN_META[plan.slug], plan.slug).toBeDefined();
    for (const slug of Object.keys(PLAN_META)) expect(PLANS.some((p) => p.slug === slug), `meta for unknown plan ${slug}`).toBe(true);
  });
  it("judged index has unique slugs", () => {
    expect(new Set(judged.map((j) => j.slug)).size).toBe(judged.length);
  });
});
