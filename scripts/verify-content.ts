/**
 * Runs every curated problem's reference solution through the real judge (via
 * the same driver generator the app uses) and checks it passes every test.
 *   npx tsx scripts/verify-content.ts [slug-filter]
 */
import { readFileSync } from "node:fs";
import { buildProgram, splitFunctionOutput } from "../lib/judge/harness";
import { outputsMatch } from "../lib/judge/compare";

const JUDGE = process.env.JUDGE_URL ?? "http://localhost:2358";
const TOKEN = process.env.JUDGE_API_TOKEN ?? "dev-judge-token-change-me";
const filter = process.argv[2];

type P = {
  slug: string;
  mode: "FUNCTION";
  functionSpec: never;
  referenceCode: string;
  timeLimitMs: number;
  testCases: { input: string; expectedOutput: string }[];
};

async function main() {
  const { problems } = JSON.parse(readFileSync("content/problems.json", "utf8")) as { problems: P[] };
  let failed = 0;
  for (const p of problems) {
    if (filter && !p.slug.includes(filter)) continue;
    const res = await fetch(`${JUDGE}/execute`, {
      method: "POST",
      headers: { "content-type": "application/json", "x-judge-token": TOKEN },
      body: JSON.stringify({
        language: "python",
        source: buildProgram("FUNCTION", p.functionSpec, "PYTHON", p.referenceCode),
        tests: p.testCases.map((t, id) => ({ id, input: t.input })),
        timeLimitMs: p.timeLimitMs,
        memoryLimitMb: 256,
      }),
    }).then((r) => r.json());
    if (!res.compile?.ok) {
      console.log(`FAIL ${p.slug}: compile`, res);
      failed++;
      continue;
    }
    const bad = res.results
      .map((r: { status: string; stdout: string; stderr: string; timeMs: number }, i: number) => {
        const out = splitFunctionOutput(r.stdout).result;
        const ok = r.status === "OK" && out !== null && outputsMatch(out, p.testCases[i].expectedOutput);
        return ok ? null : `#${i} ${r.status} ${r.timeMs}ms ${r.stderr.slice(0, 200)}`;
      })
      .filter(Boolean);
    const maxMs = Math.max(...res.results.map((r: { timeMs: number }) => r.timeMs));
    console.log(`${bad.length ? "FAIL" : "ok  "} ${p.slug} (${p.testCases.length} tests, max ${maxMs}ms)`, bad.join("; "));
    if (bad.length) failed++;
  }
  console.log(failed ? `${failed} problem(s) failed` : "all problems verified");
  process.exit(failed ? 1 : 0);
}
main();
