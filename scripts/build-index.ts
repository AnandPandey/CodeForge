/**
 * Writes content/judged-index.json: a small index (slug, title, difficulty, topics, origin) of every
 * judged problem in content/built. Plans and tests use it so they never have to load the large
 * built files. Run after content:build:  npm run content:index
 */
import { readdirSync, readFileSync, writeFileSync } from "node:fs";

type P = { slug: string; title: string; difficulty: string; topics: string[]; tags?: string[] };
const rows: { slug: string; title: string; difficulty: string; topics: string[]; origin: "catalog" | "original"; module: string }[] = [];
for (const f of readdirSync("content/built").filter((f) => f.endsWith(".json")).sort()) {
  const mod = f.replace(/\.json$/, "");
  for (const p of JSON.parse(readFileSync(`content/built/${f}`, "utf8")).problems as P[]) {
    rows.push({ slug: p.slug, title: p.title, difficulty: p.difficulty, topics: p.topics, origin: mod.startsWith("originals") ? "original" : "catalog", module: mod });
  }
}
rows.sort((a, b) => a.slug.localeCompare(b.slug));
writeFileSync("content/judged-index.json", JSON.stringify(rows, null, 1) + "\n");
console.log(`wrote content/judged-index.json (${rows.length} problems)`);
