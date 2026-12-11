import { describe, expect, it } from "vitest";
import { answersMatch, jsonEqual } from "@/lib/judge/compare";
import { specialJudges } from "@/lib/judge/special";

describe("answersMatch (FUNCTION problems)", () => {
  it("compares JSON structurally and ignores formatting", () => {
    expect(answersMatch("[1, 2,3]\n", "[1,2,3]", "LINES")).toBe(true);
    expect(answersMatch("[1,2]", "[1,2,3]", "LINES")).toBe(false);
    expect(answersMatch('"a b"', '"a b"', "LINES")).toBe(true);
    expect(answersMatch("true", "false", "LINES")).toBe(false);
  });
  it("uses a tolerance for non-integer numbers only", () => {
    expect(answersMatch("2.50000", "2.5", "LINES")).toBe(true);
    expect(answersMatch("2.51", "2.5", "LINES")).toBe(false);
    expect(jsonEqual(3, 4)).toBe(false);
    expect(jsonEqual(1e9, 1e9 + 1)).toBe(false);
  });
  it("ANY_ORDER ignores top-level order only", () => {
    expect(answersMatch("[3,1,2]", "[1,2,3]", "ANY_ORDER")).toBe(true);
    expect(answersMatch("[[2,1],[3]]", "[[3],[2,1]]", "ANY_ORDER")).toBe(true);
    expect(answersMatch("[[1,2],[3]]", "[[3],[2,1]]", "ANY_ORDER")).toBe(false);
    expect(answersMatch("[1,2]", "[1,2,3]", "ANY_ORDER")).toBe(false);
    expect(answersMatch("[1,1,2]", "[1,2,2]", "ANY_ORDER")).toBe(false);
  });
  it("ANY_ORDER_NESTED ignores inner order too", () => {
    expect(answersMatch("[[2,1],[3]]", "[[3],[1,2]]", "ANY_ORDER_NESTED")).toBe(true);
    expect(answersMatch("[[1,2],[3]]", "[[3],[1,4]]", "ANY_ORDER_NESTED")).toBe(false);
  });
  it("falls back to text comparison when an answer is not JSON", () => {
    expect(answersMatch("hello", "hello\n", "LINES")).toBe(true);
    expect(answersMatch("hello", "world", "LINES")).toBe(false);
  });
});

describe("special judges", () => {
  it("accepts any longest palindrome that is a substring", () => {
    const j = specialJudges["longest-palindromic-substring"];
    expect(j(["babad"], "bab", "aba")).toBe(true);
    expect(j(["babad"], "bab", "bab")).toBe(true);
    expect(j(["babad"], "bab", "bad")).toBe(false);
    expect(j(["babad"], "bab", "b")).toBe(false);
    expect(j(["abc"], "a", "d")).toBe(false);
  });
  it("accepts any valid topological order, and [] only when impossible", () => {
    const j = specialJudges["course-schedule-ii"];
    expect(j([4, [[1, 0], [2, 0], [3, 1], [3, 2]]], [0, 1, 2, 3], [0, 2, 1, 3])).toBe(true);
    expect(j([4, [[1, 0], [2, 0], [3, 1], [3, 2]]], [0, 1, 2, 3], [1, 0, 2, 3])).toBe(false);
    expect(j([2, [[1, 0], [0, 1]]], [], [])).toBe(true);
    expect(j([2, [[1, 0], [0, 1]]], [], [0, 1])).toBe(false);
    expect(j([2, [[1, 0]]], [0, 1], [0, 0])).toBe(false);
  });
  it("accepts any alphabet order consistent with the dictionary", () => {
    const j = specialJudges["alien-dictionary"];
    expect(j([["wrt", "wrf", "er", "ett", "rftt"]], "wertf", "wertf")).toBe(true);
    expect(j([["wrt", "wrf", "er", "ett", "rftt"]], "wertf", "wertf".split("").reverse().join(""))).toBe(false);
    expect(j([["abc", "ab"]], "", "")).toBe(true);
    expect(j([["abc", "ab"]], "", "abc")).toBe(false);
    expect(j([["z", "x"]], "zx", "zx")).toBe(true);
    expect(j([["z", "x"]], "zx", "xz")).toBe(false);
    expect(j([["z", "x"]], "zx", "z")).toBe(false);
  });
});
