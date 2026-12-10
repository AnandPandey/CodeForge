import { z } from "zod";

export type ParsedTest = { input: string; expectedOutput: string; isSample?: boolean; name?: string };

const jsonTests = z
  .array(
    z.object({
      input: z.string().max(4_000_000),
      expectedOutput: z.string().max(4_000_000).optional(),
      output: z.string().max(4_000_000).optional(),
      isSample: z.boolean().optional(),
    }),
  )
  .max(500);

/** Parses the JSON test format: [{ "input": "...", "expectedOutput": "..." }, ...]. */
export function parseJsonTests(text: string): ParsedTest[] {
  let data: unknown;
  try {
    data = JSON.parse(text);
  } catch {
    throw new Error("Test file is not valid JSON");
  }
  if (data && typeof data === "object" && !Array.isArray(data) && "tests" in data) data = (data as { tests: unknown }).tests;
  const parsed = jsonTests.safeParse(data);
  if (!parsed.success) {
    const issue = parsed.error.issues[0];
    throw new Error(`Invalid test JSON at ${issue.path.join(".") || "root"}: ${issue.message}`);
  }
  return parsed.data.map((t, i) => {
    const expected = t.expectedOutput ?? t.output;
    if (expected === undefined) throw new Error(`Test ${i + 1} has no expectedOutput`);
    return { input: t.input, expectedOutput: expected, isSample: t.isSample ?? false };
  });
}

const IN_EXT = /\.(in|input)(\.txt)?$/i;
const OUT_EXT = /\.(out|output|ans|answer|a)(\.txt)?$/i;

/** Returns ["in"|"out", key] for test-like file names, else null. */
export function classifyTestFile(path: string): ["in" | "out", string] | null {
  const dir = path.includes("/") ? path.slice(0, path.lastIndexOf("/") + 1) : "";
  const base = path.slice(dir.length);
  if (IN_EXT.test(base)) return ["in", dir + base.replace(IN_EXT, "")];
  if (OUT_EXT.test(base)) return ["out", dir + base.replace(OUT_EXT, "")];
  // input1.txt / output1.txt, input_1.txt
  const m = base.match(/^(input|output|in|out)[_-]?(\d+)\.txt$/i);
  if (m) return [m[1].toLowerCase().startsWith("in") ? "in" : "out", dir + m[2]];
  return null;
}

const naturalKey = (s: string) => s.replace(/\d+/g, (d) => d.padStart(8, "0"));

/**
 * Pairs input/output files by name (1.in + 1.out, input1.txt + output1.txt).
 * Returns the matched tests in natural order and the names of unmatched files.
 */
export function pairTestFiles(files: Map<string, string>) {
  const ins = new Map<string, string>();
  const outs = new Map<string, string>();
  for (const [path, text] of files) {
    const c = classifyTestFile(path);
    if (!c) continue;
    (c[0] === "in" ? ins : outs).set(c[1], text);
  }
  const tests: ParsedTest[] = [];
  const unmatched: string[] = [];
  for (const key of [...ins.keys()].sort((a, b) => naturalKey(a).localeCompare(naturalKey(b)))) {
    if (outs.has(key)) tests.push({ input: ins.get(key)!, expectedOutput: outs.get(key)!, name: key });
    else unmatched.push(`${key} (no output file)`);
  }
  for (const key of outs.keys()) if (!ins.has(key)) unmatched.push(`${key} (no input file)`);
  return { tests, unmatched };
}

/** Normalizes line endings and guarantees a trailing newline on inputs (many programs expect it). */
export function normalizeTest(t: ParsedTest): ParsedTest {
  const input = t.input.replace(/\r\n?/g, "\n");
  return {
    ...t,
    input: input.length && !input.endsWith("\n") ? input + "\n" : input,
    expectedOutput: t.expectedOutput.replace(/\r\n?/g, "\n"),
  };
}
