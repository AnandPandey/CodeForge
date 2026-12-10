/** Output checkers. Pure functions, unit-tested in tests/unit/compare.test.ts. */
export type CheckerKind = "LINES" | "TOKENS" | "FLOAT";

/** Normalizes line endings, strips trailing whitespace per line and trailing blank lines. */
export function normalizeLines(s: string) {
  const lines = s.replace(/\r\n?/g, "\n").split("\n").map((l) => l.replace(/\s+$/, ""));
  while (lines.length && lines[lines.length - 1] === "") lines.pop();
  while (lines.length && lines[0] === "") lines.shift();
  return lines;
}

const tokens = (s: string) => s.split(/\s+/).filter(Boolean);

function floatEqual(a: string, b: string) {
  if (a === b) return true;
  const x = Number(a);
  const y = Number(b);
  if (!Number.isFinite(x) || !Number.isFinite(y)) return false;
  const diff = Math.abs(x - y);
  return diff <= 1e-6 || diff <= 1e-6 * Math.max(Math.abs(x), Math.abs(y));
}

export function outputsMatch(actual: string, expected: string, checker: CheckerKind = "LINES") {
  if (checker === "LINES") {
    const a = normalizeLines(actual);
    const e = normalizeLines(expected);
    return a.length === e.length && a.every((line, i) => line === e[i]);
  }
  const a = tokens(actual);
  const e = tokens(expected);
  if (a.length !== e.length) return false;
  return checker === "TOKENS" ? a.every((t, i) => t === e[i]) : a.every((t, i) => floatEqual(t, e[i]));
}
