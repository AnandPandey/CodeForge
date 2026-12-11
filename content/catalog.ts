/**
 * The problem catalog: every problem from NeetCode's public problem list
 * (content/vendor/neetcode-problem-site-data.json, from github.com/neetcode-gh/leetcode,
 * MIT licensed — see content/vendor/NEETCODE_LICENSE.txt). Only factual metadata is
 * used: title, difficulty, topic pattern, list membership and the LeetCode slug.
 * No problem statements are taken from it.
 */
import { readFileSync } from "node:fs";
import path from "node:path";

export type CatalogEntry = {
  slug: string;
  title: string;
  difficulty: "EASY" | "MEDIUM" | "HARD";
  pattern: string;
  topic: string;
  blind75: boolean;
  neetcode150: boolean;
  premium: boolean;
  freeLink: string | null;
  order: number;
};

/** NeetCode pattern -> CodeForge roadmap topic slug. */
export const PATTERN_TOPICS: Record<string, string> = {
  "Arrays & Hashing": "arrays-hashing",
  "Two Pointers": "two-pointers",
  "Sliding Window": "sliding-window",
  Stack: "stack",
  "Binary Search": "binary-search",
  "Linked List": "linked-list",
  Trees: "trees",
  Tries: "tries",
  "Heap / Priority Queue": "heap",
  Backtracking: "backtracking",
  Graphs: "graphs",
  "Advanced Graphs": "advanced-graphs",
  "1-D Dynamic Programming": "dynamic-programming",
  "2-D Dynamic Programming": "dynamic-programming",
  Greedy: "greedy",
  Intervals: "intervals",
  "Math & Geometry": "math-geometry",
  "Bit Manipulation": "bit-manipulation",
};

export const DATASET_ATTRIBUTION =
  "Problem metadata (title, difficulty, pattern, list membership) from NeetCode's public problem list, github.com/neetcode-gh/leetcode (MIT).";
export const DATASET_URL = "https://github.com/neetcode-gh/leetcode";

type Raw = {
  problem: string;
  pattern: string;
  link: string;
  difficulty: string;
  blind75?: boolean;
  neetcode150?: boolean;
  premium?: boolean;
  freeLink?: string;
};

export function loadCatalog(root = process.cwd()): CatalogEntry[] {
  const raw = JSON.parse(readFileSync(path.join(root, "content/vendor/neetcode-problem-site-data.json"), "utf8")) as Raw[];
  const seen = new Set<string>();
  const out: CatalogEntry[] = [];
  raw.forEach((r, i) => {
    // NeetCode's "JavaScript" pattern is a separate set of JS-language drills, not DSA problems.
    if (!PATTERN_TOPICS[r.pattern]) return;
    const slug = r.link.replace(/\/$/, "");
    if (seen.has(slug)) return;
    seen.add(slug);
    out.push({
      slug,
      title: r.problem,
      difficulty: r.difficulty.toUpperCase() as CatalogEntry["difficulty"],
      pattern: r.pattern,
      topic: PATTERN_TOPICS[r.pattern],
      blind75: Boolean(r.blind75),
      neetcode150: Boolean(r.neetcode150),
      premium: Boolean(r.premium),
      freeLink: r.freeLink ?? null,
      order: i,
    });
  });
  return out;
}

export const leetcodeUrl = (slug: string) => `https://leetcode.com/problems/${slug}/`;

/** Statement shown for catalog problems CodeForge does not judge yet. */
export function referenceStatement(e: CatalogEntry) {
  return [
    `**${e.title}** is part of the CodeForge practice list (${e.pattern}).`,
    "",
    "CodeForge does not host a statement or tests for this problem yet, so it cannot be run or judged here. " +
      `Read and solve it on ${e.premium && e.freeLink ? "LintCode (free) or LeetCode (premium)" : "LeetCode"}, then mark it as solved to track your progress. ` +
      "Your notes and bookmarks work as usual.",
  ].join("\n");
}
