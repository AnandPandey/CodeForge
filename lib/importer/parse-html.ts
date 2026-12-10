/**
 * Extracts a coding problem from an arbitrary contest HTML page.
 *
 * Contest sites use very different markup, so extraction works in layers:
 *  1. user-supplied CSS selectors (configurable extraction rules), if given;
 *  2. known structural patterns (title/header classes, section-title headings,
 *     <pre> blocks under "Sample Input"/"Sample Output", input/output tables);
 *  3. keyword heuristics on headings ("Input", "Output format", "Constraints"...);
 *  4. regexes over the page text for time/memory limits, difficulty and tags.
 *
 * Nothing is guessed silently: every field that could not be found is listed
 * in `missing`, and the user reviews/edits everything before saving.
 * Uploaded HTML is parsed as data only — it is never executed or rendered raw.
 */
import * as cheerio from "cheerio";
import type { AnyNode, Element } from "domhandler";
import TurndownService from "turndown";

export type ExtractionRules = Partial<
  Record<"title" | "statement" | "inputFormat" | "outputFormat" | "constraints" | "sampleInput" | "sampleOutput", string>
>;

export type ParsedExample = { input: string; output: string; explanation?: string };

export type ParsedProblem = {
  title: string | null;
  label: string | null;
  statement: string | null;
  inputFormat: string | null;
  outputFormat: string | null;
  constraints: string | null;
  examples: ParsedExample[];
  notes: string | null;
  timeLimitMs: number | null;
  memoryLimitKb: number | null;
  difficulty: "EASY" | "MEDIUM" | "HARD" | null;
  tags: string[];
  starterCode: { language: "PYTHON" | "JAVA" | "CPP" | "JAVASCRIPT"; code: string } | null;
  functionSignature: string | null;
  /** Fields that were not detected and need the user's attention. */
  missing: string[];
  warnings: string[];
};

type SectionKind =
  | "statement"
  | "input"
  | "output"
  | "constraints"
  | "examples"
  | "sampleInput"
  | "sampleOutput"
  | "explanation"
  | "notes"
  | "starter"
  | "ignore";

const MAX_HEADING_LEN = 60;

/** Classifies heading text. `inExamples` makes a bare "Input"/"Output" mean a sample block. */
export function classifyHeading(raw: string, inExamples: boolean): SectionKind | null {
  const t = raw
    .toLowerCase()
    .replace(/[:.\s]+$/g, "")
    .replace(/\s+/g, " ")
    .trim();
  if (!t || t.length > MAX_HEADING_LEN) return null;
  if (/^(sample|example)s?\s*(test\s*)?(case\s*)?(#?\s*\d+\s*)?(input|in)(\s*#?\s*\d+)?$/.test(t)) return "sampleInput";
  if (/^(sample|example)s?\s*(test\s*)?(case\s*)?(#?\s*\d+\s*)?(output|out)(\s*#?\s*\d+)?$/.test(t)) return "sampleOutput";
  if (/^((sample|example)s?(\s+(test|tests|case|cases|test cases|input and output|i\/o))?(\s+\d+)?|test cases?|input\s*\/\s*output examples?)$/.test(t))
    return "examples";
  if (/^(input|output)\s*(#?\d+)?$/.test(t) && inExamples) return t.startsWith("in") ? "sampleInput" : "sampleOutput";
  if (/^(input|the input|input format|input specification|input description|inputs?)$/.test(t)) return "input";
  if (/^(output|the output|output format|output specification|output description|outputs?)$/.test(t)) return "output";
  if (/^(constraints?|limits|bounds|subtasks?|scoring|constraints and subtasks)$/.test(t)) return "constraints";
  if (/^(explanation|explanations?( of samples?)?|sample explanation|example explanation|explanation \d+)$/.test(t)) return "explanation";
  if (/^(notes?|remarks?|hints?|comments?)$/.test(t)) return "notes";
  if (/^(problem|problem statement|statement|description|problem description|task|story|legend)$/.test(t)) return "statement";
  if (/^(starter code|code template|template|function signature|signature|code stub|function description)$/.test(t)) return "starter";
  if (/^(time limit|memory limit|tags?|difficulty|author|source|submit|submissions?|status|discuss|editorial)/.test(t)) return "ignore";
  return null;
}

const turndown = new TurndownService({ headingStyle: "atx", codeBlockStyle: "fenced", bulletListMarker: "-" });
turndown.remove(["script", "style", "noscript", "iframe", "object", "embed", "form", "button", "input", "select", "textarea"] as never);
// Only keep images with safe sources (http/https or inline data images).
turndown.addRule("safeImages", {
  filter: ["img"],
  replacement: (_c, node) => {
    const el = node as unknown as { getAttribute(n: string): string | null };
    const src = (el.getAttribute("src") ?? "").trim();
    if (!/^(https?:\/\/|data:image\/(png|jpe?g|gif|webp);)/i.test(src)) return "";
    return `![${(el.getAttribute("alt") ?? "").replace(/[\[\]]/g, "")}](${src})`;
  },
});
// Keep <sup>/<sub> readable in Markdown.
turndown.addRule("sup", { filter: ["sup"], replacement: (c) => `^${c}` });
turndown.addRule("sub", { filter: ["sub"], replacement: (c) => `_${c}` });

/** Converts an HTML fragment to Markdown, normalizing common LaTeX delimiters to $...$. */
export function htmlToMarkdown(html: string) {
  const md = turndown
    .turndown(html)
    .replace(/\$\$\$([^$]+?)\$\$\$/g, (_m, x) => `$${x.replace(/\\\\/g, "\\")}$`)
    .replace(/\\\((.+?)\\\)/g, (_m, x) => `$${x}$`)
    .replace(/\n{3,}/g, "\n\n")
    .trim();
  return md || null;
}

function textOf($: cheerio.CheerioAPI, el: AnyNode) {
  return $(el).text().replace(/\s+/g, " ").trim();
}

/** Text of a <pre>/<code> sample block, preserving line breaks. */
function preText($: cheerio.CheerioAPI, el: AnyNode) {
  const $el = $(el).clone();
  // Some sites put each line in its own <div> inside <pre>.
  $el.find("div").each((_, d) => {
    $(d).append("\n");
  });
  $el.find("br").replaceWith("\n");
  return $el
    .text()
    .replace(/\r\n?/g, "\n")
    .replace(/ /g, " ")
    .replace(/^\n+/, "")
    .replace(/\s+$/, "");
}

function isHeadingElement($: cheerio.CheerioAPI, el: Element): string | null {
  const tag = el.tagName?.toLowerCase();
  const text = textOf($, el);
  if (!text || text.length > MAX_HEADING_LEN) return null;
  if (/^h[1-6]$/.test(tag) || tag === "dt" || tag === "legend" || tag === "caption") return text;
  const cls = ($(el).attr("class") ?? "").toLowerCase();
  if (/(section-title|sectiontitle|heading|header-title|^title$|\btitle\b|caption|label)/.test(cls) && $(el).children("pre,table,ul,ol,p").length === 0)
    return text;
  // <p><strong>Input</strong></p> or a bare <strong>/<b> line
  if ((tag === "p" || tag === "div") && $(el).children().length === 1) {
    const only = $(el).children().first();
    const otag = only.get(0)?.tagName?.toLowerCase();
    if ((otag === "strong" || otag === "b") && textOf($, only.get(0)!) === text) return text;
  }
  if ((tag === "strong" || tag === "b") && classifyHeading(text, true)) return text;
  return null;
}

type Block = { kind: "heading"; text: string; el: Element } | { kind: "content"; el: AnyNode };

/** Flattens the page into headings and content blocks in document order. */
function linearize($: cheerio.CheerioAPI, root: AnyNode): Block[] {
  const out: Block[] = [];
  const walk = (node: AnyNode) => {
    for (const child of $(node).contents().toArray()) {
      if (child.type === "text") {
        if ((child as unknown as { data: string }).data.trim()) out.push({ kind: "content", el: child });
        continue;
      }
      if (child.type !== "tag") continue;
      const el = child as Element;
      const heading = isHeadingElement($, el);
      if (heading) {
        out.push({ kind: "heading", text: heading, el });
        continue;
      }
      const tag = el.tagName.toLowerCase();
      if (tag === "pre" || tag === "table" || tag === "p" || tag === "ul" || tag === "ol" || tag === "img") {
        out.push({ kind: "content", el });
        continue;
      }
      // Descend into wrappers that contain headings; otherwise keep the wrapper as one block.
      const hasHeadingInside = $(el)
        .find("*")
        .toArray()
        .some((d) => d.type === "tag" && isHeadingElement($, d as Element));
      if (hasHeadingInside || $(el).find("pre").length > 0) walk(el);
      else out.push({ kind: "content", el });
    }
  };
  walk(root);
  return out;
}

function parseTimeLimit(text: string): number | null {
  const m = text.match(/time\s*limit(?:\s*per\s*test)?\s*[:\-–]?\s*([\d.]+)\s*(ms|milliseconds?|s|secs?|seconds?)\b/i);
  if (!m) return null;
  const v = parseFloat(m[1]);
  const ms = /^ms|milli/i.test(m[2]) ? v : v * 1000;
  return Number.isFinite(ms) && ms > 0 ? Math.round(Math.min(Math.max(ms, 100), 15000)) : null;
}

function parseMemoryLimit(text: string): number | null {
  const m = text.match(/memory\s*limit(?:\s*per\s*test)?\s*[:\-–]?\s*([\d.]+)\s*(kb|kib|kilobytes?|mb|mib|megabytes?|m|gb|gib|gigabytes?)\b/i);
  if (!m) return null;
  const v = parseFloat(m[1]);
  const unit = m[2].toLowerCase();
  const kb = unit.startsWith("k") ? v : unit.startsWith("g") ? v * 1024 * 1024 : v * 1024;
  return Number.isFinite(kb) && kb > 0 ? Math.round(Math.min(Math.max(kb, 16384), 1048576)) : null;
}

function detectLanguage(code: string): NonNullable<ParsedProblem["starterCode"]>["language"] {
  if (/#include|std::|using namespace/.test(code)) return "CPP";
  if (/\b(public|private)\s+(static\s+)?\w+[\w<>\[\]]*\s+\w+\s*\(|class\s+\w+\s*\{[\s\S]*System\./.test(code)) return "JAVA";
  if (/\bdef\s+\w+\s*\(|^\s*import\s+\w+$/m.test(code)) return "PYTHON";
  if (/\bfunction\b|=>|\bconst\b|\blet\b|console\.log/.test(code)) return "JAVASCRIPT";
  return "PYTHON";
}

function selectHtml($: cheerio.CheerioAPI, selector: string | undefined) {
  if (!selector) return null;
  try {
    const found = $(selector);
    if (!found.length) return null;
    return found
      .toArray()
      .map((e) => $.html(e))
      .join("\n");
  } catch {
    return null; // invalid selector
  }
}

function selectTexts($: cheerio.CheerioAPI, selector: string | undefined) {
  if (!selector) return [];
  try {
    return $(selector)
      .toArray()
      .map((e) => preText($, e));
  } catch {
    return [];
  }
}

export function parseProblemHtml(html: string, rules: ExtractionRules = {}): ParsedProblem {
  const warnings: string[] = [];
  const $ = cheerio.load(html);
  $("script, style, noscript, iframe, object, embed, form, button, input, select, textarea, link, meta, nav, footer").remove();
  const fullText = $("body").text().replace(/\s+/g, " ");

  // ---- Title --------------------------------------------------------------
  let title: string | null = null;
  const fromRule = rules.title ? (() => { try { return $(rules.title).first().text().trim(); } catch { return ""; } })() : "";
  if (fromRule) title = fromRule;
  if (!title) {
    for (const sel of [".problem-title", ".problemTitle", "#problem-title", ".header .title", ".problem-statement .title", "h1", "h2", ".title"]) {
      const t = $(sel).first().text().replace(/\s+/g, " ").trim();
      if (t && t.length <= 150 && !classifyHeading(t, false)) {
        title = t;
        break;
      }
    }
  }
  if (!title) title = $("title").first().text().replace(/\s+/g, " ").trim() || null;
  // ---- Sections by heading ------------------------------------------------
  const root = $(".problem-statement").get(0) ?? $(".problem").get(0) ?? $("main").get(0) ?? $("body").get(0) ?? $.root().get(0)!;
  const blocks = linearize($, root);
  const sections: Record<SectionKind, AnyNode[]> = {
    statement: [], input: [], output: [], constraints: [], examples: [], sampleInput: [], sampleOutput: [], explanation: [], notes: [], starter: [], ignore: [],
  };
  const sampleIns: string[] = [];
  const sampleOuts: string[] = [];
  const explanations: string[] = [];
  let current: SectionKind = "statement";
  let inExamples = false;
  let sawTitle = false;
  let sawSection = false;
  // An "ignore" heading (e.g. "Time limit") only swallows content next to it, in the same parent.
  let ignoreParent: unknown = null;
  let beforeIgnore: SectionKind = "statement";
  for (const b of blocks) {
    if (b.kind === "heading") {
      const kind = classifyHeading(b.text, inExamples);
      if (kind === "ignore") {
        if (current !== "ignore") beforeIgnore = current;
        ignoreParent = b.el.parent;
        current = "ignore";
        continue;
      }
      if (kind) {
        sawSection = true;
        current = kind;
        if (kind === "examples" || kind === "sampleInput" || kind === "sampleOutput") inExamples = true;
        else if (kind !== "explanation") inExamples = false;
        continue;
      }
      if (!sawTitle && title && b.text.includes(title)) {
        sawTitle = true;
        continue; // the problem title heading itself
      }
      if (!title && !sawTitle && !sawSection) {
        // First unlabeled heading before any section: use it as the title.
        title = b.text;
        sawTitle = true;
        continue;
      }
      if (current === "ignore") current = "statement";
      sections[current].push(b.el);
      continue;
    }
    const el = b.el;
    if (current === "ignore" && el.parent !== ignoreParent) current = beforeIgnore;
    if (current === "sampleInput" || current === "sampleOutput") {
      const pre = el.type === "tag" && (el as Element).tagName === "pre" ? [el] : $(el).find("pre").toArray();
      const texts = pre.length ? pre.map((p) => preText($, p)) : [preText($, el)].filter((t) => t.trim());
      (current === "sampleInput" ? sampleIns : sampleOuts).push(...texts);
      continue;
    }
    if (current === "examples") {
      // Tables with Input | Output columns, or consecutive <pre> pairs.
      const tables = el.type === "tag" && (el as Element).tagName === "table" ? [el] : $(el).find("table").toArray();
      let handled = false;
      for (const table of tables) {
        const headers = $(table).find("tr").first().find("th,td").toArray().map((c) => textOf($, c).toLowerCase());
        const inCol = headers.findIndex((h) => /input/.test(h));
        const outCol = headers.findIndex((h) => /output/.test(h));
        if (inCol >= 0 && outCol >= 0) {
          $(table)
            .find("tr")
            .slice(1)
            .each((_, tr) => {
              const cells = $(tr).find("td").toArray();
              if (cells[inCol] && cells[outCol]) {
                sampleIns.push(preText($, cells[inCol]));
                sampleOuts.push(preText($, cells[outCol]));
              }
            });
          handled = true;
        }
      }
      if (!handled) {
        const pres = el.type === "tag" && (el as Element).tagName === "pre" ? [el] : $(el).find("pre").toArray();
        if (pres.length) {
          for (const p of pres) (sampleIns.length > sampleOuts.length ? sampleOuts : sampleIns).push(preText($, p));
          handled = true;
        }
      }
      if (!handled && textOf($, el)) explanations.push($.html(el));
      continue;
    }
    if (current === "explanation") {
      explanations.push($.html(el));
      continue;
    }
    sections[current].push(el);
  }

  let label: string | null = null;
  if (title) {
    const m = title.match(/^(?:problem\s+)?([A-Z]\d{0,2}|\d{1,3})\s*[.:)\-–]\s+(.+)$/i);
    if (m) {
      label = m[1].toUpperCase();
      title = m[2].trim();
    }
    title = title.replace(/\s*[|\-–]\s*(codeforces|leetcode|hackerrank|codechef|atcoder|kattis|online judge).*$/i, "").trim() || title;
  }

  const toMd = (nodes: AnyNode[]) => (nodes.length ? htmlToMarkdown(nodes.map((n) => $.html(n)).join("\n")) : null);

  let statement = selectHtml($, rules.statement) ? htmlToMarkdown(selectHtml($, rules.statement)!) : toMd(sections.statement);
  const inputFormat = selectHtml($, rules.inputFormat) ? htmlToMarkdown(selectHtml($, rules.inputFormat)!) : toMd(sections.input);
  const outputFormat = selectHtml($, rules.outputFormat) ? htmlToMarkdown(selectHtml($, rules.outputFormat)!) : toMd(sections.output);
  let constraints = selectHtml($, rules.constraints) ? htmlToMarkdown(selectHtml($, rules.constraints)!) : toMd(sections.constraints);
  const notes = toMd(sections.notes);

  // Strip time/memory limit lines from the statement header (they are captured separately).
  if (statement) {
    statement = statement
      .split("\n")
      .filter((l) => {
        const plain = l.replace(/[*_`]/g, "").trim();
        return !/^(time|memory)\s*limit|^(difficulty|tags?)\s*:|^(input|output)\s*:?\s*(standard|stdin|stdout)/i.test(plain);
      })
      .join("\n")
      .replace(/\n{3,}/g, "\n\n")
      .trim() || null;
  }

  // Constraints are often an unlabeled bullet list in the input section; pull "Constraints" lines from it.
  if (!constraints && inputFormat && /constraints?/i.test(inputFormat)) {
    const idx = inputFormat.search(/constraints?/i);
    constraints = inputFormat.slice(idx).replace(/^constraints?\s*:?\s*/i, "").trim() || null;
  }

  // ---- Examples -------------------------------------------------------------
  const ruleIns = selectTexts($, rules.sampleInput);
  const ruleOuts = selectTexts($, rules.sampleOutput);
  const ins = ruleIns.length ? ruleIns : sampleIns;
  const outs = ruleOuts.length ? ruleOuts : sampleOuts;
  if (!ins.length && !outs.length) {
    // Fallback: <pre> blocks preceded by text mentioning input/output.
    const pres = $("pre").toArray();
    for (const p of pres) {
      const prev = textOf($, $(p).prev().get(0) ?? p).toLowerCase();
      if (/output/.test(prev)) outs.push(preText($, p));
      else if (/input/.test(prev)) ins.push(preText($, p));
    }
  }
  if (ins.length !== outs.length && (ins.length || outs.length)) {
    warnings.push(`Found ${ins.length} sample input(s) but ${outs.length} sample output(s); unmatched samples were dropped.`);
  }
  const n = Math.min(ins.length, outs.length);
  const explanationMd = explanations.length ? htmlToMarkdown(explanations.join("\n")) : null;
  const examples: ParsedExample[] = Array.from({ length: n }, (_, i) => ({
    input: ins[i],
    output: outs[i],
    ...(n === 1 && explanationMd ? { explanation: explanationMd } : {}),
  }));
  if (n > 1 && explanationMd) warnings.push("Sample explanations were found; they were added to the notes.");

  // ---- Starter code / signature -------------------------------------------
  let starterCode: ParsedProblem["starterCode"] = null;
  const starterEl = $("pre.starter-code, pre.template, .starter-code pre, .code-template pre, code.starter-code").first();
  const starterNodes = starterEl.length ? [starterEl.get(0)!] : sections.starter;
  if (starterNodes.length) {
    const preEl = starterNodes.map((nd) => (nd.type === "tag" && (nd as Element).tagName === "pre" ? nd : $(nd).find("pre").get(0))).find(Boolean);
    const code = preEl ? preText($, preEl) : starterNodes.map((nd) => $(nd).text()).join("\n").trim();
    if (code) starterCode = { language: detectLanguage(code), code };
  }
  const sigMatch = fullText.match(/(?:function signature|implement(?: the function)?)\s*:?\s*`?([A-Za-z_][\w<>\[\], ]*\s+[A-Za-z_]\w*\s*\([^)]*\))/i);
  const functionSignature = sigMatch ? sigMatch[1].trim() : null;

  // ---- Metadata -------------------------------------------------------------
  const timeLimitMs = parseTimeLimit(fullText);
  const memoryLimitKb = parseMemoryLimit(fullText);
  const diff = fullText.match(/difficulty\s*[:\-]?\s*(easy|medium|hard)\b/i);
  const difficulty = diff ? (diff[1].toUpperCase() as ParsedProblem["difficulty"]) : null;
  const tagsMatch = fullText.match(/\btags?\s*:\s*([a-z0-9 ,\-+#/]+?)(?:\s{2,}|$|\.|time limit|memory limit)/i);
  const tags = tagsMatch
    ? tagsMatch[1]
        .split(/[,/]/)
        .map((t) => t.trim().toLowerCase())
        .filter((t) => t && t.length <= 40)
        .slice(0, 10)
    : [];

  const extraNotes = [notes, n > 1 ? explanationMd : null].filter(Boolean).join("\n\n") || null;

  const missing: string[] = [];
  if (!title) missing.push("title");
  if (!statement) missing.push("statement");
  if (!inputFormat) missing.push("inputFormat");
  if (!outputFormat) missing.push("outputFormat");
  if (!constraints) missing.push("constraints");
  if (!examples.length) missing.push("examples");
  if (!timeLimitMs) missing.push("timeLimit");
  if (!memoryLimitKb) missing.push("memoryLimit");

  return {
    title,
    label,
    statement,
    inputFormat,
    outputFormat,
    constraints,
    examples,
    notes: extraNotes,
    timeLimitMs,
    memoryLimitKb,
    difficulty,
    tags,
    starterCode,
    functionSignature,
    missing,
    warnings,
  };
}
