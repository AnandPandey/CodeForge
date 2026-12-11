import { readFileSync, readdirSync } from "node:fs";
import { buildProgram, splitFunctionOutput } from "@/lib/judge/harness";
import { answersMatch, type CheckerKind } from "@/lib/judge/compare";
import type { ProblemSig } from "@/lib/judge/spec";

export const JUDGE = process.env.JUDGE_URL ?? "http://localhost:2358";
export const TOKEN = process.env.JUDGE_API_TOKEN ?? "dev-judge-token-change-me";

export type Lang = "PYTHON" | "JAVA" | "CPP" | "JAVASCRIPT";
const judgeLang = { PYTHON: "python", JAVA: "java", CPP: "cpp", JAVASCRIPT: "javascript" } as const;

export async function rawExecute(body: unknown) {
  const res = await fetch(`${JUDGE}/execute`, {
    method: "POST",
    headers: { "content-type": "application/json", "x-judge-token": TOKEN },
    body: JSON.stringify(body),
  });
  return { status: res.status, body: await res.json() };
}

type Built = {
  slug: string;
  functionSpec: ProblemSig;
  checker: CheckerKind;
  specialJudge: string | null;
  timeLimitMs: number;
  testCases: { input: string; expectedOutput: string }[];
};
let problems: Record<string, Built> | undefined;
export function curated(slug: string): Built {
  if (!problems) {
    problems = {};
    for (const f of readdirSync("content/built")) {
      for (const p of JSON.parse(readFileSync(`content/built/${f}`, "utf8")).problems as Built[]) problems[p.slug] = p;
    }
  }
  const p = problems[slug];
  if (!p) throw new Error(`no built problem ${slug}`);
  return p;
}

/** Runs a FUNCTION-mode solution on all of a built problem's tests; returns per-test pass/fail. */
export async function runCurated(slug: string, language: Lang, code: string) {
  const p = curated(slug);
  const { body } = await rawExecute({
    language: judgeLang[language],
    source: buildProgram("FUNCTION", p.functionSpec, language, code),
    tests: p.testCases.map((t, id) => ({ id, input: t.input })),
    timeLimitMs: p.timeLimitMs,
    memoryLimitMb: 256,
  });
  if (!body.compile.ok) return { compileError: body.compile.output as string, passed: [] as boolean[], results: [] };
  const passed: boolean[] = body.results.map((r: { status: string; stdout: string }, i: number) => {
    const out = splitFunctionOutput(r.stdout).result;
    return (
      r.status === "OK" &&
      out !== null &&
      answersMatch(out, p.testCases[i].expectedOutput, p.checker, { input: p.testCases[i].input, specialJudge: p.specialJudge })
    );
  });
  return { compileError: null, passed, results: body.results as { status: string; stdout: string; stderr: string }[] };
}

export const judgeUp = async () => {
  try {
    return (await fetch(`${JUDGE}/health`)).ok;
  } catch {
    return false;
  }
};
