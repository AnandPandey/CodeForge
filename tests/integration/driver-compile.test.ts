/**
 * Every distinct problem signature must produce a driver that compiles in Java
 * and C++ and parses in JavaScript. Solutions here deliberately do nothing:
 * we only check that the generated wrapper is valid, using the sample input of
 * a real built problem with that signature shape.
 */
import { beforeAll, describe, expect, it } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { buildProgram } from "@/lib/judge/harness";
import { functionStarter } from "@/lib/templates";
import type { ProblemSig } from "@/lib/judge/spec";
import { judgeUp, rawExecute } from "./judge-helpers";

type Built = { slug: string; functionSpec: ProblemSig; testCases: { input: string; isSample: boolean }[] };

const shape = (s: ProblemSig) => JSON.stringify(s, (k, v) => (k === "name" || k === "className" || k === "encode" || k === "decode" ? undefined : v));

const problems: Built[] = readdirSync("content/built")
  .filter((f) => f.endsWith(".json"))
  .flatMap((f) => JSON.parse(readFileSync(`content/built/${f}`, "utf8")).problems as Built[]);
const unique = new Map<string, Built>();
for (const p of problems) if (!unique.has(shape(p.functionSpec))) unique.set(shape(p.functionSpec), p);

beforeAll(async () => {
  if (!(await judgeUp())) throw new Error("Judge is not running (docker compose up -d judge)");
});

/** Starter code whose method bodies throw, so Java accepts methods with non-void returns. */
function throwing(sig: ProblemSig, lang: "JAVA" | "CPP" | "JAVASCRIPT" | "PYTHON") {
  const code = functionStarter(sig, lang);
  if (lang === "JAVA") return code.replace(/\{\n\s+\n\s+\}/g, "{ throw new UnsupportedOperationException(); }");
  if (lang === "PYTHON") return code.replace(/\n(\s+)pass\n/g, "\n$1raise NotImplementedError()\n");
  return code;
}

describe(`generated drivers for ${unique.size} distinct signature shapes`, () => {
  for (const lang of ["JAVA", "CPP", "JAVASCRIPT", "PYTHON"] as const) {
    it(`${lang}: all shapes compile/parse`, async () => {
      const list = [...unique.values()];
      const failures: string[] = [];
      for (let i = 0; i < list.length; i += 6) {
        await Promise.all(
          list.slice(i, i + 6).map(async (p) => {
            const sample = p.testCases.find((t) => t.isSample)!;
            const { body } = await rawExecute({
              language: { JAVA: "java", CPP: "cpp", JAVASCRIPT: "javascript", PYTHON: "python" }[lang],
              source: buildProgram("FUNCTION", p.functionSpec, lang, throwing(p.functionSpec, lang)),
              tests: [{ id: 0, input: sample.input }],
              timeLimitMs: 4000,
              memoryLimitMb: 256,
            });
            if (!body.compile?.ok) failures.push(`${p.slug}: ${String(body.compile?.output ?? JSON.stringify(body)).slice(0, 500)}`);
            else if (/SyntaxError|IndentationError/.test(body.results[0]?.stderr ?? "")) failures.push(`${p.slug}: ${body.results[0].stderr.slice(0, 300)}`);
          }),
        );
      }
      expect(failures).toEqual([]);
    }, 900_000);
  }
});
