import { describe, expect, it } from "vitest";
import { computeStreak, longestStreak } from "@/lib/streak";

const now = new Date("2026-12-10T15:00:00Z");

describe("streaks", () => {
  it("counts consecutive days ending today", () => {
    expect(computeStreak(new Set(["2026-12-10", "2026-12-09", "2026-12-08", "2026-12-05"]), now)).toBe(3);
  });
  it("still counts a streak ending yesterday", () => {
    expect(computeStreak(new Set(["2026-12-09", "2026-12-08"]), now)).toBe(2);
  });
  it("is zero after a missed day", () => {
    expect(computeStreak(new Set(["2026-12-08"]), now)).toBe(0);
    expect(computeStreak(new Set(), now)).toBe(0);
  });
  it("finds the longest run", () => {
    expect(longestStreak(new Set(["2026-01-01", "2026-01-02", "2026-01-03", "2026-02-01"]))).toBe(3);
  });
});
