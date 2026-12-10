import { parseProblemHtml, type ExtractionRules, type ParsedProblem } from "./parse-html";
import { decodeText, readZip } from "./zip";
import { normalizeTest, pairTestFiles, parseJsonTests, type ParsedTest } from "./tests";

export const MAX_UPLOAD_BYTES = 20 * 1024 * 1024;
export const MAX_HTML_BYTES = 2 * 1024 * 1024;

export type ImportDraft = {
  fileName: string;
  parsed: ParsedProblem;
  /** Judge tests found alongside the HTML (hidden by default). */
  tests: ParsedTest[];
  testWarnings: string[];
  originalHtml: string;
};

const isHtml = (name: string) => /\.html?$/i.test(name);
const MIME: Record<string, string> = { png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", gif: "image/gif", webp: "image/webp" };

/** Replaces relative <img src> that point into the ZIP with inline data URIs (small images only). */
function inlineImages(html: string, dir: string, files: Map<string, Uint8Array>) {
  return html.replace(/(<img\b[^>]*\bsrc\s*=\s*["'])([^"']+)(["'])/gi, (m, pre, src: string, post) => {
    if (/^(https?:|data:|\/\/)/i.test(src)) return m;
    const parts = (dir + src).split("/");
    const stack: string[] = [];
    for (const p of parts) {
      if (p === "..") stack.pop();
      else if (p && p !== ".") stack.push(p);
    }
    const bytes = files.get(stack.join("/"));
    const ext = src.split(".").pop()?.toLowerCase() ?? "";
    if (!bytes || !MIME[ext] || bytes.byteLength > 300 * 1024) return m;
    return `${pre}data:${MIME[ext]};base64,${Buffer.from(bytes).toString("base64")}${post}`;
  });
}

export function parseHtmlFile(fileName: string, html: string, rules: ExtractionRules): ImportDraft {
  if (html.length > MAX_HTML_BYTES) throw new Error(`${fileName} is larger than 2 MB`);
  return { fileName, parsed: parseProblemHtml(html, rules), tests: [], testWarnings: [], originalHtml: html };
}

/**
 * A ZIP may hold one problem (statement.html + tests/1.in, 1.out, ...) or several
 * (one folder per problem). Tests are taken from the HTML file's folder and its
 * tests/ subfolder; a tests.json file in those places is also accepted.
 */
export function parseZipPackage(fileName: string, data: Uint8Array, rules: ExtractionRules): ImportDraft[] {
  const files = readZip(data);
  const htmlPaths = [...files.keys()].filter(isHtml).sort();
  if (!htmlPaths.length) throw new Error(`${fileName}: no .html/.htm file found in the ZIP`);
  const drafts: ImportDraft[] = [];
  for (const htmlPath of htmlPaths) {
    const dir = htmlPath.includes("/") ? htmlPath.slice(0, htmlPath.lastIndexOf("/") + 1) : "";
    const html = inlineImages(decodeText(files.get(htmlPath)!), dir, files);
    const draft = parseHtmlFile(`${fileName}/${htmlPath}`, html, rules);
    // Only attach tests when this is the only HTML in its folder (otherwise ownership is ambiguous).
    const siblings = htmlPaths.filter((p) => p.startsWith(dir) && !p.slice(dir.length).includes("/"));
    if (siblings.length === 1) {
      const candidates = new Map<string, string>();
      for (const [path, bytes] of files) {
        const rel = path.slice(dir.length);
        if (!path.startsWith(dir) || isHtml(path)) continue;
        if (!rel.includes("/") || /^(tests?|testcases|data)\//i.test(rel)) {
          if (/(^|\/)tests\.json$/i.test(rel)) {
            try {
              draft.tests.push(...parseJsonTests(decodeText(bytes)));
            } catch (err) {
              draft.testWarnings.push(`${path}: ${(err as Error).message}`);
            }
          } else {
            candidates.set(path, decodeText(bytes));
          }
        }
      }
      const { tests, unmatched } = pairTestFiles(candidates);
      draft.tests.push(...tests);
      if (unmatched.length) draft.testWarnings.push(`Unmatched test files: ${unmatched.slice(0, 10).join(", ")}`);
      draft.tests = draft.tests.map(normalizeTest);
    } else {
      draft.testWarnings.push("Several HTML files share this folder, so test files were not attached automatically.");
    }
    drafts.push(draft);
  }
  return drafts;
}

/** Parses an uploaded tests file (JSON or ZIP of .in/.out pairs). */
export function parseTestUpload(fileName: string, data: Uint8Array) {
  if (/\.json$/i.test(fileName)) return { tests: parseJsonTests(decodeText(data)).map(normalizeTest), warnings: [] as string[] };
  if (/\.zip$/i.test(fileName)) {
    const files = readZip(data);
    const texts = new Map<string, string>();
    const warnings: string[] = [];
    let json: ParsedTest[] = [];
    for (const [path, bytes] of files) {
      if (/(^|\/)tests\.json$/i.test(path)) json = parseJsonTests(decodeText(bytes));
      else texts.set(path, decodeText(bytes));
    }
    const { tests, unmatched } = pairTestFiles(texts);
    if (unmatched.length) warnings.push(`Unmatched files: ${unmatched.slice(0, 10).join(", ")}`);
    const all = [...json, ...tests].map(normalizeTest);
    if (!all.length) throw new Error("No test cases found (expected 1.in/1.out pairs or tests.json)");
    return { tests: all, warnings };
  }
  throw new Error("Upload a .json or .zip file");
}
