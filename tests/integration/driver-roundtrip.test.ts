/**
 * Runtime check of every value type's input parsing and output printing in
 * every language: an `Echo` design class has one method per type that returns
 * its argument unchanged. The judge's answer must equal the input.
 * (RandomList/GraphNode are covered by the deep-copy problems in drivers.test.ts.)
 */
import { beforeAll, describe, expect, it } from "vitest";
import { buildProgram, splitFunctionOutput } from "@/lib/judge/harness";
import { cppType } from "@/lib/judge/harness";
import { JAVA_TYPES } from "@/lib/judge/harness";
import { jsonEqual, parseAnswer } from "@/lib/judge/compare";
import type { ClassSig } from "@/lib/judge/spec";
import { judgeUp, rawExecute } from "./judge-helpers";

const CASES: [string, unknown][] = [
  ["int", -2147483648],
  ["int", 2147483647],
  ["long", 4000000000],
  ["uint32", 4294967295],
  ["uint32", 0],
  ["double", 1.5],
  ["boolean", true],
  ["string", 'a"b\c\n\té中'],
  ["string", ""],
  ["char", "x"],
  ["int[]", [3, -1, 2]],
  ["int[]", []],
  ["long[]", [4000000000, -5]],
  ["double[]", [0.5, 2.25]],
  ["boolean[]", [true, false, true]],
  ["string[]", ["a", "", 'q"r']],
  ["char[]", ["a", "b"]],
  ["int[][]", [[1, 2], [], [3]]],
  ["string[][]", [["a"], [], ["b", "c"]]],
  ["char[][]", [["a", "b"], ["c", "d"]]],
  ["list<int>", [5, 6]],
  ["list<long>", [4000000000]],
  ["list<double>", [1.5]],
  ["list<boolean>", [false, true]],
  ["list<string>", ["x", "y z"]],
  ["list<list<int>>", [[1], [], [2, 3]]],
  ["list<list<string>>", [["a"], ["b", "c"]]],
  ["ListNode", [1, 2, 3]],
  ["ListNode", []],
  ["ListNode[]", [[1], [], [2, 3]]],
  ["TreeNode", [1, 2, 3, null, 4, 5]],
  ["TreeNode", []],
  ["TreeNode", [1, null, 2, null, 3]],
];

const sig: ClassSig = {
  kind: "class",
  className: "Echo",
  constructorParams: [],
  methods: CASES.map(([t], i) => ({ name: `e${i}`, params: [{ name: "x", type: t as never }], returnType: t as never })),
};

const SOURCES = {
  PYTHON: `class Echo:\n${CASES.map((_, i) => `    def e${i}(self, x):\n        return x`).join("\n")}\n`,
  JAVASCRIPT: `class Echo {\n${CASES.map((_, i) => `    e${i}(x) { return x; }`).join("\n")}\n}\n`,
  JAVA: `class Echo {\n${CASES.map(([t], i) => `    public ${JAVA_TYPES[t]} e${i}(${JAVA_TYPES[t]} x) { return x; }`).join("\n")}\n}\n`,
  CPP: `class Echo {\npublic:\n${CASES.map(([t], i) => `    ${cppType(t)} e${i}(${cppType(t)} x) { return x; }`).join("\n")}\n};\n`,
} as const;

const input =
  JSON.stringify(["Echo", ...CASES.map((_, i) => `e${i}`)]) + "\n" + JSON.stringify([[], ...CASES.map(([, v]) => [v])]) + "\n";

beforeAll(async () => {
  if (!(await judgeUp())) throw new Error("Judge is not running (docker compose up -d judge)");
});

describe("value-type round trip through each language's driver", () => {
  for (const lang of ["PYTHON", "JAVASCRIPT", "JAVA", "CPP"] as const) {
    it(`${lang} echoes every type unchanged`, async () => {
      const { body } = await rawExecute({
        language: { PYTHON: "python", JAVASCRIPT: "javascript", JAVA: "java", CPP: "cpp" }[lang],
        source: buildProgram("FUNCTION", sig, lang, SOURCES[lang]),
        tests: [{ id: 0, input }],
        timeLimitMs: 4000,
        memoryLimitMb: 256,
      });
      expect(body.compile?.ok, JSON.stringify(body.compile)).toBe(true);
      const r = body.results[0];
      expect(r.status, r.stderr).toBe("OK");
      const out = parseAnswer(splitFunctionOutput(r.stdout).result ?? "");
      expect(out.ok).toBe(true);
      const got = (out as { value: unknown[] }).value;
      expect(got.length).toBe(CASES.length + 1);
      const mismatches = CASES.flatMap(([t, v], i) => (jsonEqual(got[i + 1], v) ? [] : [`${t} ${JSON.stringify(v)} -> ${JSON.stringify(got[i + 1])}`]));
      expect(mismatches).toEqual([]);
    }, 180_000);
  }
});
