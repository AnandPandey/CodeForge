import { describe, expect, it } from "vitest";
import { strToU8, zipSync } from "fflate";
import { readZip, safeEntryPath, ZipError } from "@/lib/importer/zip";
import { classifyTestFile, normalizeTest, pairTestFiles, parseJsonTests } from "@/lib/importer/tests";

describe("safeEntryPath", () => {
  it.each([
    ["tests/1.in", "tests/1.in"],
    ["./a/./b.txt", "a/b.txt"],
    ["../evil", null],
    ["a/../../evil", null],
    ["/etc/passwd", null],
    ["C:/windows/x", null],
    ["a\\..\\b", null],
  ])("%s -> %s", (input, expected) => expect(safeEntryPath(input)).toBe(expected));
});

describe("readZip", () => {
  it("extracts a problem package", () => {
    const zip = zipSync({ "statement.html": strToU8("<h1>x</h1>"), "tests/1.in": strToU8("1"), "tests/1.out": strToU8("2") });
    const files = readZip(zip);
    expect([...files.keys()].sort()).toEqual(["statement.html", "tests/1.in", "tests/1.out"]);
  });

  it("rejects zip bombs (huge, highly compressible entries)", () => {
    const zip = zipSync({ "bomb.txt": new Uint8Array(20 * 1024 * 1024) }, { level: 9 });
    expect(() => readZip(zip)).toThrow(ZipError);
  });

  it("rejects path traversal entries", () => {
    const zip = zipSync({ "../../evil.txt": strToU8("x") });
    expect(() => readZip(zip)).toThrow(/Unsafe path/);
  });

  it("rejects archives with too many files", () => {
    const many: Record<string, Uint8Array> = {};
    for (let i = 0; i < 1001; i++) many[`f${i}.txt`] = strToU8("x");
    expect(() => readZip(zipSync(many))).toThrow(/more than/);
  });

  it("rejects garbage", () => {
    expect(() => readZip(strToU8("not a zip"))).toThrow(ZipError);
  });
});

describe("test files", () => {
  it("classifies common naming schemes", () => {
    expect(classifyTestFile("tests/1.in")).toEqual(["in", "tests/1"]);
    expect(classifyTestFile("tests/1.ans")).toEqual(["out", "tests/1"]);
    expect(classifyTestFile("input3.txt")).toEqual(["in", "3"]);
    expect(classifyTestFile("output3.txt")).toEqual(["out", "3"]);
    expect(classifyTestFile("statement.html")).toBeNull();
  });

  it("pairs inputs with outputs in natural order and reports unmatched files", () => {
    const files = new Map([
      ["tests/10.in", "ten"],
      ["tests/10.out", "TEN"],
      ["tests/2.in", "two"],
      ["tests/2.out", "TWO"],
      ["tests/3.in", "three"],
    ]);
    const { tests, unmatched } = pairTestFiles(files);
    expect(tests.map((t) => t.input)).toEqual(["two", "ten"]);
    expect(unmatched).toEqual(["tests/3 (no output file)"]);
  });

  it("parses the JSON format", () => {
    const tests = parseJsonTests('[{"input":"5\\n1 2 3 4 5","expectedOutput":"15"},{"input":"1","output":"1"}]');
    expect(tests).toEqual([
      { input: "5\n1 2 3 4 5", expectedOutput: "15", isSample: false },
      { input: "1", expectedOutput: "1", isSample: false },
    ]);
    expect(() => parseJsonTests('[{"input": 5}]')).toThrow(/Invalid test JSON/);
    expect(() => parseJsonTests("nope")).toThrow(/not valid JSON/);
  });

  it("normalizes CRLF and adds a trailing newline to input", () => {
    expect(normalizeTest({ input: "1\r\n2", expectedOutput: "3\r\n" })).toEqual({ input: "1\n2\n", expectedOutput: "3\n" });
  });
});
