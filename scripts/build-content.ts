/**
 * Builds judged problem content.
 *
 *   npx tsx scripts/build-content.ts <module> [<module> ...]
 *   npx tsx scripts/build-content.ts --all
 *
 * For each module in content/problemset/: runs `python content/build.py <module>`
 * to get statements + test inputs, validates every input against the problem
 * signature, then runs the Python reference solution on the real judge (through
 * the same drivers users are judged with) to produce the expected outputs.
 * Writes content/built/<module>.json. Fails loudly if a reference solution
 * errors, times out, or produces an invalid answer.
 */
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, readdirSync, unlinkSync, writeFileSync } from "node:fs";
import path from "node:path";
import { buildProgram, splitFunctionOutput } from "../lib/judge/harness";
import { validateSig, validateSigInput, type ProblemSig } from "../lib/judge/spec";
import { parseAnswer } from "../lib/judge/compare";

const JUDGE = process.env.JUDGE_URL ?? "http://localhost:2358";
const TOKEN = process.env.JUDGE_API_TOKEN ?? "dev-judge-token-change-me";
const ROOT = path.resolve(__dirname, "..");

type DraftProblem = {
  module: string;
  slug: string;
  title: string;
  difficulty: "EASY" | "MEDIUM" | "HARD";
  functionSpec: ProblemSig;
  referenceCode: string;
  timeLimitMs: number;
  memoryLimitKb: number;
  examples: { input: string; explanation?: string; output?: string }[];
  testCases: { input: string; isSample: boolean; expectedOutput?: string }[];
  [k: string]: unknown;
};

type CatalogEntry = { problem: string; link: string; difficulty: string };
const catalog = new Map<string, CatalogEntry>(
  (JSON.parse(readFileSync(path.join(ROOT, "content/vendor/neetcode-problem-site-data.json"), "utf8")) as CatalogEntry[]).map((e) => [
    e.link.replace(/\/$/, ""),
    e,
  ]),
);

async function execute(source: string, inputs: string[], timeLimitMs: number, memoryLimitMb: number) {
  const res = await fetch(`${JUDGE}/execute`, {
    method: "POST",
    headers: { "content-type": "application/json", "x-judge-token": TOKEN },
    body: JSON.stringify({ language: "python", source, tests: inputs.map((input, id) => ({ id, input })), timeLimitMs, memoryLimitMb }),
  });
  if (res.status === 429) {
    await new Promise((r) => setTimeout(r, 2000));
    return execute(source, inputs, timeLimitMs, memoryLimitMb);
  }
  const body = await res.json();
  if (!res.ok) throw new Error(`judge error ${res.status}: ${JSON.stringify(body)}`);
  return body as {
    compile: { ok: boolean; output: string };
    results: { status: string; stdout: string; stderr: string; timeMs: number }[];
  };
}

async function buildModule(name: string) {
  const draftPath = path.join(ROOT, `content/problems.draft.${name}.json`);
  execFileSync(process.env.PYTHON ?? "python", [path.join(ROOT, "content/build.py"), name], { stdio: "inherit" });
  const { problems } = JSON.parse(readFileSync(draftPath, "utf8")) as { problems: DraftProblem[] };
  unlinkSync(draftPath);
  const errors: string[] = [];
  for (const p of problems) {
    const fail = (msg: string) => errors.push(`${p.slug}: ${msg}`);
    const sigErr = validateSig(p.functionSpec);
    if (sigErr) {
      fail(`invalid signature: ${sigErr}`);
      continue;
    }
    const cat = catalog.get(p.slug);
    if (!/^originals(_|$)/.test(name)) {
      if (!cat) fail("slug is not in the NeetCode dataset (content/vendor)");
      else if (cat.difficulty.toUpperCase() !== p.difficulty) fail(`difficulty ${p.difficulty} != dataset ${cat.difficulty}`);
    }
    const bad = p.testCases.map((t, i) => [i, validateSigInput(p.functionSpec, t.input)] as const).find(([, e]) => e);
    if (bad) {
      fail(`test ${bad[0] + 1}: ${bad[1]}`);
      continue;
    }
    const source = buildProgram("FUNCTION", p.functionSpec, "PYTHON", p.referenceCode);
    const outputs: string[] = [];
    let maxMs = 0;
    for (let start = 0; start < p.testCases.length; start += 100) {
      const chunk = p.testCases.slice(start, start + 100);
      const run = await execute(source, chunk.map((t) => t.input), p.timeLimitMs, Math.round(p.memoryLimitKb / 1024));
      if (!run.compile.ok) {
        fail(`reference does not compile: ${run.compile.output.slice(0, 400)}`);
        break;
      }
      run.results.forEach((r, i) => {
        maxMs = Math.max(maxMs, r.timeMs);
        const { result } = splitFunctionOutput(r.stdout);
        if (r.status !== "OK" || result === null) {
          fail(`reference failed on test ${start + i + 1} (${r.status}): ${r.stderr.slice(-400)}`);
          return;
        }
        const parsed = parseAnswer(result);
        if (!parsed.ok) fail(`reference produced invalid JSON on test ${start + i + 1}`);
        else if (typeof parsed.value === "string" && /^[A-Z_]+$/.test(parsed.value) && parsed.value.length > 12) {
          fail(`reference produced driver error marker ${parsed.value} on test ${start + i + 1}`);
        }
        outputs.push(result.trim());
      });
    }
    if (outputs.length !== p.testCases.length) continue;
    p.testCases.forEach((t, i) => (t.expectedOutput = outputs[i]));
    p.examples = p.examples.map((e, i) => ({ ...e, output: outputs[i] }));
    const hidden = p.testCases.filter((t) => !t.isSample).length;
    if (hidden < 5) fail(`only ${hidden} hidden tests (need at least 5)`);
    console.log(`ok   ${p.slug} (${p.testCases.length} tests, ref max ${maxMs}ms)`);
  }
  if (errors.length) {
    console.error(`\n${errors.length} problem(s) in ${name} failed:\n- ${errors.join("\n- ")}`);
    return false;
  }
  mkdirSync(path.join(ROOT, "content/built"), { recursive: true });
  const out = problems.map((p) => {
    const rest: Record<string, unknown> = { ...p };
    delete rest.module;
    return rest;
  });
  writeFileSync(path.join(ROOT, `content/built/${name}.json`), JSON.stringify({ version: 2, problems: out }));
  console.log(`wrote content/built/${name}.json (${problems.length} problems)`);
  return true;
}

async function main() {
  const args = process.argv.slice(2);
  const names =
    args[0] === "--all"
      ? readdirSync(path.join(ROOT, "content/problemset"))
          .filter((f) => f.endsWith(".py") && !f.startsWith("_"))
          .map((f) => f.slice(0, -3))
      : args;
  if (!names.length) throw new Error("usage: build-content.ts <module...> | --all");
  let ok = true;
  for (const n of names) ok = (await buildModule(n)) && ok;
  process.exitCode = ok ? 0 : 1;
}
main();
