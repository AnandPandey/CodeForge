import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { classifyHeading, parseProblemHtml } from "@/lib/importer/parse-html";

const fixture = (name: string) => readFileSync(`tests/fixtures/${name}`, "utf8");

describe("parseProblemHtml", () => {
  it("parses a Codeforces-style page", () => {
    const p = parseProblemHtml(fixture("cf-style.html"));
    expect(p.title).toBe("Sum of Range");
    expect(p.label).toBe("A");
    expect(p.timeLimitMs).toBe(1000);
    expect(p.memoryLimitKb).toBe(256 * 1024);
    expect(p.statement).toContain("Print their sum");
    expect(p.statement).toContain("$n$");
    expect(p.inputFormat).toContain("first line contains");
    expect(p.outputFormat).toContain("the sum");
    expect(p.examples).toEqual([
      { input: "5\n1 2 3 4 5", output: "15" },
      { input: "3\n10 20 30", output: "60" },
    ]);
    expect(p.notes).toContain("1+2+3+4+5");
    expect(p.missing).toEqual(["constraints"]);
  });

  it("parses a university-style page with h2 sections and a sample table", () => {
    const p = parseProblemHtml(fixture("university-style.html"));
    expect(p.title).toBe("Balanced Teams");
    expect(p.label).toBe("C");
    expect(p.timeLimitMs).toBe(2000);
    expect(p.memoryLimitKb).toBe(128 * 1024);
    expect(p.difficulty).toBe("MEDIUM");
    expect(p.statement).toContain("two teams");
    expect(p.constraints).toContain("1 ≤ n ≤ 20");
    expect(p.examples).toHaveLength(2);
    expect(p.examples[1]).toEqual({ input: "3\n10 1 1", output: "8" });
    expect(p.missing).toEqual([]);
  });

  it("parses bold-label pages and reports missing fields honestly", () => {
    const p = parseProblemHtml(fixture("plain-style.html"));
    expect(p.title).toBe("Reverse Words");
    expect(p.examples).toEqual([
      { input: "hello big world", output: "world big hello" },
      { input: "one", output: "one" },
    ]);
    expect(p.missing).toEqual(expect.arrayContaining(["constraints", "timeLimit", "memoryLimit"]));
    expect(p.missing).not.toContain("examples");
  });

  it("never carries scripts or event handlers into extracted text", () => {
    const p = parseProblemHtml(fixture("cf-style.html"));
    const all = JSON.stringify(p);
    expect(all).not.toMatch(/alert|onclick|steal\(/);
    const u = JSON.stringify(parseProblemHtml(fixture("university-style.html")));
    expect(u).not.toMatch(/javascript:|onerror/);
  });

  it("applies user-supplied extraction rules first", () => {
    const html = `<div id="t">My Title</div><section class="s"><p>Custom statement</p></section>
      <pre class="si">1</pre><pre class="so">2</pre>`;
    const p = parseProblemHtml(html, { title: "#t", statement: ".s", sampleInput: ".si", sampleOutput: ".so" });
    expect(p.title).toBe("My Title");
    expect(p.statement).toBe("Custom statement");
    expect(p.examples).toEqual([{ input: "1", output: "2" }]);
  });

  it("handles a page with nothing recognizable", () => {
    const p = parseProblemHtml("<html><body><p>hello</p></body></html>");
    expect(p.missing).toEqual(expect.arrayContaining(["title", "examples", "inputFormat", "outputFormat"]));
  });
});

describe("classifyHeading", () => {
  it.each([
    ["Input Format", false, "input"],
    ["Input", true, "sampleInput"],
    ["Sample Input 2", false, "sampleInput"],
    ["Example Output", false, "sampleOutput"],
    ["Constraints:", false, "constraints"],
    ["Examples", false, "examples"],
    ["Explanation", false, "explanation"],
    ["Some random heading", false, null],
  ])("%s (inExamples=%s) -> %s", (text, inEx, kind) => {
    expect(classifyHeading(text, inEx)).toBe(kind);
  });
});
