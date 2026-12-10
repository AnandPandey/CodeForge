import { describe, expect, it } from "vitest";
import { outputsMatch } from "@/lib/judge/compare";

describe("outputsMatch", () => {
  it("LINES ignores trailing whitespace and trailing blank lines", () => {
    expect(outputsMatch("15  \n\n", "15")).toBe(true);
    expect(outputsMatch("1 2\r\n3\n", "1 2\n3")).toBe(true);
    expect(outputsMatch("1  2", "1 2")).toBe(false);
    expect(outputsMatch("1\n2", "1 2")).toBe(false);
    expect(outputsMatch("", "0")).toBe(false);
  });
  it("TOKENS ignores all whitespace layout", () => {
    expect(outputsMatch("1\n2   3", "1 2 3", "TOKENS")).toBe(true);
    expect(outputsMatch("1 2", "1 2 3", "TOKENS")).toBe(false);
  });
  it("FLOAT uses 1e-6 tolerance", () => {
    expect(outputsMatch("0.3333333", "0.33333333", "FLOAT")).toBe(true);
    expect(outputsMatch("0.334", "0.333", "FLOAT")).toBe(false);
    expect(outputsMatch("abc 1.0", "abc 1", "FLOAT")).toBe(true);
  });
});
