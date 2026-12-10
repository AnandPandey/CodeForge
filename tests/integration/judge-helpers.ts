import { readFileSync } from "node:fs";
import { buildProgram, splitFunctionOutput } from "@/lib/judge/harness";
import { outputsMatch } from "@/lib/judge/compare";
import type { FunctionSpec } from "@/lib/templates";

export const JUDGE = process.env.JUDGE_URL ?? "http://localhost:2358";
export const TOKEN = process.env.JUDGE_API_TOKEN ?? "dev-judge-token-change-me";

type Lang = "PYTHON" | "JAVA" | "CPP" | "JAVASCRIPT";
const judgeLang = { PYTHON: "python", JAVA: "java", CPP: "cpp", JAVASCRIPT: "javascript" } as const;

export async function rawExecute(body: unknown) {
  const res = await fetch(`${JUDGE}/execute`, {
    method: "POST",
    headers: { "content-type": "application/json", "x-judge-token": TOKEN },
    body: JSON.stringify(body),
  });
  return { status: res.status, body: await res.json() };
}

let problems: Record<string, { functionSpec: FunctionSpec; testCases: { input: string; expectedOutput: string }[] }>;
export function curated(slug: string) {
  problems ??= Object.fromEntries(
    JSON.parse(readFileSync("content/problems.json", "utf8")).problems.map((p: { slug: string }) => [p.slug, p]),
  );
  return problems[slug];
}

/** Runs a FUNCTION-mode solution on all of a curated problem's tests; returns per-test pass/fail. */
export async function runCurated(slug: string, language: Lang, code: string) {
  const p = curated(slug);
  const { body } = await rawExecute({
    language: judgeLang[language],
    source: buildProgram("FUNCTION", p.functionSpec, language, code),
    tests: p.testCases.map((t, id) => ({ id, input: t.input })),
    timeLimitMs: 2000,
    memoryLimitMb: 256,
  });
  if (!body.compile.ok) return { compileError: body.compile.output as string, passed: [] as boolean[] };
  const passed: boolean[] = body.results.map((r: { status: string; stdout: string }, i: number) => {
    const out = splitFunctionOutput(r.stdout).result;
    return r.status === "OK" && out !== null && outputsMatch(out, p.testCases[i].expectedOutput);
  });
  return { compileError: null, passed, results: body.results };
}

export const judgeUp = async () => {
  try {
    return (await fetch(`${JUDGE}/health`)).ok;
  } catch {
    return false;
  }
};
