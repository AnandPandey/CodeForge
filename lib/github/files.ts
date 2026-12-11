/**
 * What gets written to the user's solutions repository, as pure functions.
 *
 *   README.md                                   generated index of everything synced
 *   <topic>/<problem>/solution.py|.cpp|.js      one file per language
 *   <topic>/<problem>/Solution.java             (Main.java for stdin/stdout problems)
 *   <topic>/<problem>/README.md                 metadata: difficulty, topic, links, runtime
 *   contests/<contest>/<problem>/...            custom problems that belong to a contest
 *   custom/<problem>/...                        other custom problems
 */
export type SyncLanguage = "PYTHON" | "JAVA" | "CPP" | "JAVASCRIPT";

export const LANG_LABEL: Record<SyncLanguage, string> = { PYTHON: "Python", JAVA: "Java", CPP: "C++", JAVASCRIPT: "JavaScript" };

export type SyncProblem = {
  slug: string;
  title: string;
  difficulty: "EASY" | "MEDIUM" | "HARD";
  source: "CURATED" | "CUSTOM";
  mode: "FUNCTION" | "STDIN_STDOUT";
  topic: { slug: string; name: string } | null;
  externalUrl: string | null;
  difficultyEstimated: boolean;
  contest: { slug: string; title: string; university: string | null; year: number | null } | null;
};

export type SyncSolution = {
  language: SyncLanguage;
  code: string;
  timeMs: number | null;
  memoryKb: number | null;
  acceptedAt: Date;
};

const safe = (s: string) => s.toLowerCase().replace(/[^a-z0-9_-]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 80) || "problem";

export function problemDir(p: SyncProblem): string {
  if (p.source === "CUSTOM") return p.contest ? `contests/${safe(p.contest.slug)}/${safe(p.slug)}` : `custom/${safe(p.slug)}`;
  return `${safe(p.topic?.slug ?? "other")}/${safe(p.slug)}`;
}

export function solutionFileName(p: Pick<SyncProblem, "mode">, language: SyncLanguage): string {
  switch (language) {
    case "PYTHON":
      return "solution.py";
    case "CPP":
      return "solution.cpp";
    case "JAVASCRIPT":
      return "solution.js";
    case "JAVA":
      return p.mode === "STDIN_STDOUT" ? "Main.java" : "Solution.java";
  }
}

export const solutionPath = (p: SyncProblem, language: SyncLanguage) => `${problemDir(p)}/${solutionFileName(p, language)}`;

const DIFF = { EASY: "Easy", MEDIUM: "Medium", HARD: "Hard" } as const;
const esc = (s: string) => s.replace(/\|/g, "\\|").replace(/\r?\n/g, " ");

export function problemReadme(p: SyncProblem, solutions: SyncSolution[]): string {
  const lines = [`# ${esc(p.title)}`, ""];
  lines.push(`- **Difficulty:** ${DIFF[p.difficulty]}${p.difficultyEstimated ? " (estimated)" : ""}`);
  if (p.topic) lines.push(`- **Topic:** ${esc(p.topic.name)}`);
  if (p.contest) {
    lines.push(`- **Contest:** ${esc(p.contest.title)}${[p.contest.university, p.contest.year].filter(Boolean).length ? ` (${[p.contest.university, p.contest.year].filter(Boolean).join(", ")})` : ""}`);
  }
  if (p.externalUrl) lines.push(`- **Problem:** ${p.externalUrl}`);
  lines.push("", "## Solutions", "", "| Language | File | Runtime | Memory | Accepted |", "| --- | --- | --- | --- | --- |");
  for (const s of [...solutions].sort((a, b) => a.language.localeCompare(b.language))) {
    const file = solutionFileName(p, s.language);
    lines.push(
      `| ${LANG_LABEL[s.language]} | [${file}](./${file}) | ${s.timeMs != null ? `${s.timeMs} ms` : "n/a"} | ${s.memoryKb != null ? `${Math.round(s.memoryKb / 1024)} MB` : "n/a"} | ${s.acceptedAt.toISOString().slice(0, 10)} |`,
    );
  }
  lines.push("", "_Accepted on [CodeForge](https://github.com/AnandPandey/CodeForge). Runtime and memory are from the judge run of the accepted submission._", "");
  return lines.join("\n");
}

export type IndexEntry = { problem: SyncProblem; languages: SyncLanguage[] };

export function rootReadme(login: string, entries: IndexEntry[]): string {
  const by = new Map<string, IndexEntry[]>();
  for (const e of entries) {
    const group = e.problem.source === "CUSTOM" ? (e.problem.contest ? `Contest: ${e.problem.contest.title}` : "Custom problems") : (e.problem.topic?.name ?? "Other");
    by.set(group, [...(by.get(group) ?? []), e]);
  }
  const lines = [`# ${login}'s solutions`, "", `${entries.length} accepted problem${entries.length === 1 ? "" : "s"}, synced from [CodeForge](https://github.com/AnandPandey/CodeForge).`, ""];
  for (const group of [...by.keys()].sort()) {
    lines.push(`## ${esc(group)}`, "", "| Problem | Difficulty | Languages |", "| --- | --- | --- |");
    for (const e of by.get(group)!.sort((a, b) => a.problem.title.localeCompare(b.problem.title))) {
      lines.push(`| [${esc(e.problem.title)}](./${problemDir(e.problem)}/README.md) | ${DIFF[e.problem.difficulty]} | ${e.languages.map((l) => LANG_LABEL[l]).sort().join(", ")} |`);
    }
    lines.push("");
  }
  return lines.join("\n");
}
