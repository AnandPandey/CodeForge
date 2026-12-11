/**
 * Remark plugin: wraps "attention words" in statements (requirements, prohibitions,
 * complexity, key data properties) in <mark> elements with semantic classes.
 * Pure text transform: it never touches code, math, links or raw HTML.
 */
type Node = { type: string; value?: string; children?: Node[]; data?: Record<string, unknown> };

const SKIP = new Set(["code", "inlineCode", "inlineMath", "math", "link", "linkReference", "definition", "html", "image", "imageReference"]);

// Longest phrases first so "must not" wins over "must".
const RULES: { cls: string; source: string }[] = [
  { cls: "hl-cplx", source: String.raw`[OΘΩ]\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)` },
  { cls: "hl-not", source: String.raw`\b(?:must not|do not|does not|should not|may not|cannot|can't|never|without|not allowed)\b` },
  { cls: "hl-must", source: String.raw`\b(?:exactly one|exactly|at most|at least|no more than|no fewer than|guaranteed|strictly|must|always)\b` },
  { cls: "hl-data", source: String.raw`\b(?:distinct|unique|sorted|in-place|in place|contiguous|non-empty|non-negative)\b` },
  { cls: "hl-ret", source: String.raw`\b(?:returns?|print)\b` },
];

const ALL = new RegExp(RULES.map((r) => `(${r.source})`).join("|"), "gi");

export function splitAttention(text: string): Node[] | null {
  const out: Node[] = [];
  let last = 0;
  let found = false;
  for (const m of text.matchAll(ALL)) {
    const idx = m.index ?? 0;
    const gi = RULES.findIndex((_, i) => m[i + 1] !== undefined);
    if (gi < 0) continue;
    found = true;
    if (idx > last) out.push({ type: "text", value: text.slice(last, idx) });
    out.push({
      type: "emphasis",
      data: { hName: "mark", hProperties: { className: [RULES[gi].cls] } },
      children: [{ type: "text", value: m[0] }],
    });
    last = idx + m[0].length;
  }
  if (!found) return null;
  if (last < text.length) out.push({ type: "text", value: text.slice(last) });
  return out;
}

function walk(node: Node) {
  if (!node.children || SKIP.has(node.type)) return;
  const next: Node[] = [];
  for (const child of node.children) {
    if (child.type === "text" && child.value) {
      next.push(...(splitAttention(child.value) ?? [child]));
    } else {
      walk(child);
      next.push(child);
    }
  }
  node.children = next;
}

export function remarkAttention() {
  return (tree: Node) => walk(tree);
}
