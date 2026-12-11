/** Output checkers. Pure functions, unit-tested in tests/unit/compare.test.ts. */
import { specialJudges } from "./special";

export type CheckerKind = "LINES" | "TOKENS" | "FLOAT" | "ANY_ORDER" | "ANY_ORDER_NESTED" | "SPECIAL";

/** Normalizes line endings, strips trailing whitespace per line and leading/trailing blank lines. */
export function normalizeLines(s: string) {
  const lines = s.replace(/\r\n?/g, "\n").split("\n").map((l) => l.replace(/\s+$/, ""));
  while (lines.length && lines[lines.length - 1] === "") lines.pop();
  while (lines.length && lines[0] === "") lines.shift();
  return lines;
}

const tokens = (s: string) => s.split(/\s+/).filter(Boolean);

export function numbersClose(x: number, y: number) {
  if (x === y) return true;
  if (!Number.isFinite(x) || !Number.isFinite(y)) return false;
  const diff = Math.abs(x - y);
  return diff <= 1e-5 || diff <= 1e-5 * Math.max(Math.abs(x), Math.abs(y));
}

function floatEqual(a: string, b: string) {
  if (a === b) return true;
  const x = Number(a);
  const y = Number(b);
  return Number.isFinite(x) && Number.isFinite(y) && numbersClose(x, y);
}

/** Text checkers for STDIN_STDOUT programs. */
export function outputsMatch(actual: string, expected: string, checker: CheckerKind = "LINES") {
  if (checker === "TOKENS" || checker === "FLOAT") {
    const a = tokens(actual);
    const e = tokens(expected);
    if (a.length !== e.length) return false;
    return checker === "TOKENS" ? a.every((t, i) => t === e[i]) : a.every((t, i) => floatEqual(t, e[i]));
  }
  const a = normalizeLines(actual);
  const e = normalizeLines(expected);
  return a.length === e.length && a.every((line, i) => line === e[i]);
}

// ---------------------------------------------------------------------------
// JSON answers (FUNCTION problems)
// ---------------------------------------------------------------------------
export function parseAnswer(text: string): { ok: true; value: unknown } | { ok: false } {
  try {
    return { ok: true, value: JSON.parse(text.trim()) };
  } catch {
    return { ok: false };
  }
}

/** Structural equality; numbers compare with a small tolerance (integers still have to be equal). */
export function jsonEqual(a: unknown, b: unknown): boolean {
  if (typeof a === "number" && typeof b === "number") return Number.isInteger(a) && Number.isInteger(b) ? a === b : numbersClose(a, b);
  if (Array.isArray(a) && Array.isArray(b)) return a.length === b.length && a.every((x, i) => jsonEqual(x, b[i]));
  return a === b;
}

/** Canonical string for sorting/multiset comparison. */
const canon = (v: unknown): string => (typeof v === "number" && !Number.isInteger(v) ? v.toFixed(4) : JSON.stringify(v));

function sortDeep(v: unknown, depth: number): unknown {
  if (!Array.isArray(v) || depth <= 0) return v;
  return v.map((x) => sortDeep(x, depth - 1)).sort((p, q) => (canon(p) < canon(q) ? -1 : canon(p) > canon(q) ? 1 : 0));
}

export function answersMatch(
  actualText: string,
  expectedText: string,
  checker: CheckerKind,
  ctx: { input?: string; specialJudge?: string | null } = {},
): boolean {
  const actual = parseAnswer(actualText);
  const expected = parseAnswer(expectedText);
  if (!actual.ok || !expected.ok) return outputsMatch(actualText, expectedText, "LINES");
  if (checker === "ANY_ORDER") {
    return Array.isArray(actual.value) && jsonEqual(sortDeep(actual.value, 1), sortDeep(expected.value, 1));
  }
  if (checker === "ANY_ORDER_NESTED") {
    return Array.isArray(actual.value) && jsonEqual(sortDeep(actual.value, 2), sortDeep(expected.value, 2));
  }
  if (checker === "SPECIAL") {
    const judge = ctx.specialJudge ? specialJudges[ctx.specialJudge] : undefined;
    if (!judge) return jsonEqual(actual.value, expected.value);
    const lines = (ctx.input ?? "").split("\n").filter((l) => l.trim() !== "").map((l) => JSON.parse(l));
    return judge(lines, expected.value, actual.value);
  }
  return jsonEqual(actual.value, expected.value);
}
