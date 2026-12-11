import { describe, expect, it } from "vitest";
import { splitAttention } from "@/lib/markdown-attention";

type Piece = { type: string; value?: string; data?: { hProperties: { className: string[] } }; children?: { value: string }[] };
const marks = (s: string) =>
  ((splitAttention(s) ?? []) as Piece[]).filter((n) => n.type === "emphasis").map((n) => [n.data!.hProperties.className[0], n.children![0].value]);

describe("splitAttention", () => {
  it("classifies requirements, prohibitions, data words and complexity", () => {
    expect(marks("You must return it; do not reuse an element. Exactly one answer, in O(n) time on sorted input.")).toEqual([
      ["hl-must", "must"],
      ["hl-ret", "return"],
      ["hl-not", "do not"],
      ["hl-must", "Exactly one"],
      ["hl-cplx", "O(n)"],
      ["hl-data", "sorted"],
    ]);
  });
  it("prefers the longer negative phrase and handles nested complexity", () => {
    expect(marks("It must not change.")).toEqual([["hl-not", "must not"]]);
    expect(marks("Runs in O((n+m) log n).")).toEqual([["hl-cplx", "O((n+m) log n)"]]);
  });
  it("leaves ordinary text alone and keeps all the original text", () => {
    expect(splitAttention("A plain sentence.")).toBeNull();
    const out = splitAttention("at most 3 items") as Piece[];
    expect(out.map((n) => n.value ?? n.children?.[0].value).join("")).toBe("at most 3 items");
  });
});
