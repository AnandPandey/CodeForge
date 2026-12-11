/**
 * Re-runs every built problem's reference solution on the real judge and checks
 * it still passes all stored tests with the problem's checker. Detects judge or
 * driver regressions and content drift.
 *   npx tsx scripts/verify-content.ts [slug-filter]
 */
import { readFileSync, readdirSync } from "node:fs";
import { buildProgram, splitFunctionOutput } from "../lib/judge/harness";
import { answersMatch, type CheckerKind } from "../lib/judge/compare";
import type { ProblemSig } from "../lib/judge/spec";

const JUDGE = process.env.JUDGE_URL ?? "http://localhost:2358";
const TOKEN = process.env.JUDGE_API_TOKEN ?? "dev-judge-token-change-me";
const filter = process.argv[2];

type P = {
  slug: string;
  functionSpec: ProblemSig;
  checker: CheckerKind;
  specialJudge: string | null;
  referenceCode: string;
  timeLimitMs: number;
  testCases: { input: string; expectedOutput: string }[];
};

async function main() {
  const problems = readdirSync("content/built")
    .filter((f) => f.endsWith(".json"))
    .flatMap((f) => JSON.parse(readFileSync(`content/built/${f}`, "utf8")).problems as P[]);
  let failed = 0;
  let checked = 0;
  for (const p of problems) {
    if (filter && !p.slug.includes(filter)) continue;
    checked++;
    const bad: string[] = [];
    for (let start = 0; start < p.testCases.length; start += 100) {
      const chunk = p.testCases.slice(start, start + 100);
      const res = await fetch(`${JUDGE}/execute`, {
        method: "POST",
        headers: { "content-type": "application/json", "x-judge-token": TOKEN },
        body: JSON.stringify({
          language: "python",
          source: buildProgram("FUNCTION", p.functionSpec, "PYTHON", p.referenceCode),
          tests: chunk.map((t, id) => ({ id, input: t.input })),
          timeLimitMs: p.timeLimitMs,
          memoryLimitMb: 256,
        }),
      }).then((r) => r.json());
      if (!res.compile?.ok) {
        bad.push(`compile: ${JSON.stringify(res).slice(0, 200)}`);
        break;
      }
      res.results.forEach((r: { status: string; stdout: string; stderr: string; timeMs: number }, i: number) => {
        const t = chunk[i];
        const out = splitFunctionOutput(r.stdout).result;
        const ok = r.status === "OK" && out !== null && answersMatch(out, t.expectedOutput, p.checker, { input: t.input, specialJudge: p.specialJudge });
        if (!ok) bad.push(`#${start + i + 1} ${r.status} ${r.stderr.slice(0, 120)}`);
      });
    }
    if (bad.length) {
      failed++;
      console.log(`FAIL ${p.slug}: ${bad.slice(0, 3).join("; ")}`);
    }
  }
  console.log(failed ? `${failed} of ${checked} problem(s) failed` : `all ${checked} problems verified`);
  process.exit(failed ? 1 : 0);
}
main();
