import type { Language } from "@/app/generated/prisma/enums";
import { CPP_TYPES, JAVA_TYPES, cppType } from "@/lib/judge/harness";
import {
  elementType,
  isClassSig,
  isRoundtripSig,
  typesUsed,
  type FunctionSig,
  type Param,
  type ProblemSig,
  type ReturnType,
} from "@/lib/judge/spec";

/** Kept for older imports: a problem's signature (function, class or roundtrip). */
export type FunctionSpec = ProblemSig;
export { JAVA_TYPES, CPP_TYPES };

// ---------------------------------------------------------------------------
// Language type names
// ---------------------------------------------------------------------------
function pyType(t: string): string {
  const base: Record<string, string> = {
    int: "int",
    long: "int",
    uint32: "int",
    double: "float",
    boolean: "bool",
    string: "str",
    char: "str",
    ListNode: "Optional[ListNode]",
    "ListNode[]": "List[Optional[ListNode]]",
    TreeNode: "Optional[TreeNode]",
    TreeNodeRef: "TreeNode",
    ListNodeCycle: "Optional[ListNode]",
    RandomList: "Optional[Node]",
    GraphNode: "Optional[Node]",
    void: "None",
  };
  if (base[t]) return base[t];
  return `List[${pyType(elementType(t)!)}]`;
}

function jsType(t: string): string {
  const base: Record<string, string> = {
    int: "number",
    long: "number",
    uint32: "number",
    double: "number",
    boolean: "boolean",
    string: "string",
    char: "character",
    ListNode: "ListNode",
    "ListNode[]": "ListNode[]",
    TreeNode: "TreeNode",
    TreeNodeRef: "TreeNode",
    ListNodeCycle: "ListNode",
    RandomList: "_Node",
    GraphNode: "_Node",
    void: "void",
  };
  if (base[t]) return base[t];
  return `${jsType(elementType(t)!)}[]`;
}

const cppParam = (p: Param) => {
  const t = cppType(p.type);
  return t.startsWith("vector<") || t === "string" ? `${t}& ${p.name}` : `${t} ${p.name}`;
};

// ---------------------------------------------------------------------------
// LeetCode-style commented definitions shown above the starter code
// ---------------------------------------------------------------------------
function definitions(sig: ProblemSig, lang: Language): string {
  const used = typesUsed(sig);
  const list = used.has("ListNode") || used.has("ListNode[]") || used.has("ListNodeCycle");
  const tree = used.has("TreeNode") || used.has("TreeNodeRef");
  const random = used.has("RandomList");
  const graph = used.has("GraphNode");
  const blocks: string[] = [];
  const c = (lines: string[], style: "slash" | "hash") =>
    style === "hash" ? lines.map((l) => `# ${l}`).join("\n") : ["/**", ...lines.map((l) => ` * ${l}`), " */"].join("\n");
  switch (lang) {
    case "PYTHON":
      if (list) blocks.push(c(["Definition for singly-linked list.", "class ListNode:", "    def __init__(self, val=0, next=None):", "        self.val = val", "        self.next = next"], "hash"));
      if (tree) blocks.push(c(["Definition for a binary tree node.", "class TreeNode:", "    def __init__(self, val=0, left=None, right=None):", "        self.val = val", "        self.left = left", "        self.right = right"], "hash"));
      if (random) blocks.push(c(["Definition for a Node.", "class Node:", "    def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):", "        self.val = int(x)", "        self.next = next", "        self.random = random"], "hash"));
      if (graph) blocks.push(c(["Definition for a Node.", "class Node:", "    def __init__(self, val = 0, neighbors = None):", "        self.val = val", "        self.neighbors = neighbors if neighbors is not None else []"], "hash"));
      break;
    case "JAVA":
      if (list) blocks.push(c(["Definition for singly-linked list.", "class ListNode {", "    int val;", "    ListNode next;", "    ListNode() {}", "    ListNode(int val) { this.val = val; }", "    ListNode(int val, ListNode next) { this.val = val; this.next = next; }", "}"], "slash"));
      if (tree) blocks.push(c(["Definition for a binary tree node.", "class TreeNode {", "    int val;", "    TreeNode left;", "    TreeNode right;", "    TreeNode() {}", "    TreeNode(int val) { this.val = val; }", "    TreeNode(int val, TreeNode left, TreeNode right) { ... }", "}"], "slash"));
      if (random) blocks.push(c(["Definition for a Node.", "class Node {", "    int val;", "    Node next;", "    Node random;", "    public Node(int val) { this.val = val; }", "}"], "slash"));
      if (graph) blocks.push(c(["Definition for a Node.", "class Node {", "    public int val;", "    public List<Node> neighbors;", "    public Node(int _val) { ... }", "}"], "slash"));
      break;
    case "CPP":
      if (list) blocks.push(c(["Definition for singly-linked list.", "struct ListNode {", "    int val;", "    ListNode *next;", "    ListNode(int x) : val(x), next(nullptr) {}", "};"], "slash"));
      if (tree) blocks.push(c(["Definition for a binary tree node.", "struct TreeNode {", "    int val;", "    TreeNode *left, *right;", "    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}", "};"], "slash"));
      if (random) blocks.push(c(["Definition for a Node.", "class Node {", "public:", "    int val;", "    Node* next;", "    Node* random;", "    Node(int _val);", "};"], "slash"));
      if (graph) blocks.push(c(["Definition for a Node.", "class Node {", "public:", "    int val;", "    vector<Node*> neighbors;", "    Node(int _val);", "};"], "slash"));
      break;
    case "JAVASCRIPT":
      if (list) blocks.push(c(["Definition for singly-linked list.", "function ListNode(val, next) {", "    this.val = (val===undefined ? 0 : val)", "    this.next = (next===undefined ? null : next)", "}"], "slash"));
      if (tree) blocks.push(c(["Definition for a binary tree node.", "function TreeNode(val, left, right) {", "    this.val = (val===undefined ? 0 : val)", "    this.left = (left===undefined ? null : left)", "    this.right = (right===undefined ? null : right)", "}"], "slash"));
      if (random) blocks.push(c(["Definition for a Node.", "function Node(val, next, random) {", "    this.val = val;", "    this.next = next;", "    this.random = random;", "}"], "slash"));
      if (graph) blocks.push(c(["Definition for a Node.", "function Node(val, neighbors) {", "    this.val = val === undefined ? 0 : val;", "    this.neighbors = neighbors === undefined ? [] : neighbors;", "}"], "slash"));
      break;
  }
  return blocks.length ? blocks.join("\n") + "\n" : "";
}

// ---------------------------------------------------------------------------
// Starter code
// ---------------------------------------------------------------------------
const defaultReturn: Record<Language, (t: ReturnType) => string> = {
  JAVA: () => "",
  CPP: () => "",
  PYTHON: () => "pass",
  JAVASCRIPT: () => "",
};

function method(lang: Language, name: string, params: Param[], ret: ReturnType, indent = "    ", isCtor = false, className = "") {
  switch (lang) {
    case "JAVA":
      return isCtor
        ? [`${indent}public ${className}(${params.map((p) => `${JAVA_TYPES[p.type]} ${p.name}`).join(", ")}) {`, `${indent}    `, `${indent}}`]
        : [`${indent}public ${JAVA_TYPES[ret]} ${name}(${params.map((p) => `${JAVA_TYPES[p.type]} ${p.name}`).join(", ")}) {`, `${indent}    `, `${indent}}`];
    case "CPP":
      return isCtor
        ? [`${indent}${className}(${params.map(cppParam).join(", ")}) {`, `${indent}    `, `${indent}}`]
        : [`${indent}${ret === "void" ? "void" : cppType(ret)} ${name}(${params.map(cppParam).join(", ")}) {`, `${indent}    `, `${indent}}`];
    case "PYTHON":
      return isCtor
        ? [`${indent}def __init__(self${params.map((p) => `, ${p.name}: ${pyType(p.type)}`).join("")}):`, `${indent}    ${defaultReturn.PYTHON(ret)}`]
        : [`${indent}def ${name}(self${params.map((p) => `, ${p.name}: ${pyType(p.type)}`).join("")}) -> ${pyType(ret)}:`, `${indent}    ${defaultReturn.PYTHON(ret)}`];
    case "JAVASCRIPT": {
      const doc = [
        `${indent}/**`,
        ...params.map((p) => `${indent} * @param {${jsType(p.type)}} ${p.name}`),
        ...(isCtor ? [] : [`${indent} * @return {${jsType(ret)}}`]),
        `${indent} */`,
      ];
      return [...doc, `${indent}${isCtor ? "constructor" : name}(${params.map((p) => p.name).join(", ")}) {`, `${indent}    `, `${indent}}`];
    }
  }
}

/** LeetCode-style starter code for a FUNCTION-mode problem. */
export function functionStarter(sig: ProblemSig, language: Language): string {
  const defs = definitions(sig, language);
  let body: string[];
  if (isClassSig(sig)) {
    const members = [
      method(language, sig.className, sig.constructorParams, "void", "    ", true, sig.className),
      ...sig.methods.map((m) => method(language, m.name, m.params, m.returnType)),
    ];
    body =
      language === "CPP"
        ? [`class ${sig.className} {`, "public:", ...members.flatMap((m) => [...m, ""]).slice(0, -1), "};"]
        : language === "PYTHON"
          ? [`class ${sig.className}:`, "", ...members.flatMap((m) => [...m, ""]).slice(0, -1)]
          : [`class ${sig.className} {`, ...members.flatMap((m) => [...m, ""]).slice(0, -1), "}"];
  } else if (isRoundtripSig(sig)) {
    const enc = { name: sig.encode, params: [{ name: sig.valueType.includes("Tree") ? "root" : "value", type: sig.valueType }], ret: "string" as ReturnType };
    const dec = { name: sig.decode, params: [{ name: "data", type: "string" as const }], ret: sig.valueType as ReturnType };
    const members = [method(language, enc.name, enc.params, enc.ret), method(language, dec.name, dec.params, dec.ret)];
    body =
      language === "CPP"
        ? [`class ${sig.className} {`, "public:", ...members[0], "", ...members[1], "};"]
        : language === "PYTHON"
          ? [`class ${sig.className}:`, "", ...members[0], "", ...members[1]]
          : [`class ${sig.className} {`, ...members[0], "", ...members[1], "}"];
  } else {
    const f = sig as FunctionSig;
    const m = method(language, f.name, f.params, f.returnType);
    if (f.returnType === "void" && language === "PYTHON") {
      m.splice(m.length - 1, 0, `        """Do not return anything, modify ${f.params[f.outputParam ?? 0].name} in-place instead."""`);
    }
    body =
      language === "CPP"
        ? ["class Solution {", "public:", ...m, "};"]
        : language === "PYTHON"
          ? ["class Solution:", ...m]
          : ["class Solution {", ...m, "}"];
  }
  return defs + body.join("\n") + "\n";
}

/** Minimal full-program templates for STDIN_STDOUT problems. */
export const STDIO_STARTERS: Record<Language, string> = {
  CPP: ["#include <bits/stdc++.h>", "using namespace std;", "", "int main() {", "    ios::sync_with_stdio(false);", "    cin.tie(nullptr);", "    ", "    return 0;", "}", ""].join("\n"),
  JAVA: [
    "import java.util.*;",
    "import java.io.*;",
    "",
    "// The public class must be named Main.",
    "public class Main {",
    "    public static void main(String[] args) throws IOException {",
    "        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));",
    "        ",
    "    }",
    "}",
    "",
  ].join("\n"),
  PYTHON: ["import sys", "", "def main():", "    data = sys.stdin.read().split()", "    ", "", "main()", ""].join("\n"),
  JAVASCRIPT: ['const data = require("fs").readFileSync(0, "utf8").split(/\\s+/).filter(Boolean);', "let pos = 0;", "const next = () => data[pos++];", "", ""].join("\n"),
};

export function starterFor(problem: { mode: string; functionSpec: unknown; starterTemplates: unknown }, lang: Language): string {
  const authored = (problem.starterTemplates as Partial<Record<Language, string>> | null)?.[lang];
  if (authored?.trim()) return authored;
  const spec = problem.functionSpec as ProblemSig | null;
  return problem.mode === "FUNCTION" && spec ? functionStarter(spec, lang) : STDIO_STARTERS[lang];
}
