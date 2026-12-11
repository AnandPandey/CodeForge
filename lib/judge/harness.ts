/**
 * Builds the program that is actually sent to the judge.
 *
 * STDIN_STDOUT problems: the user's code is a complete program and is sent as-is.
 * FUNCTION problems: the user implements LeetCode-style code (class Solution, a
 * design class, or a Codec) and we wrap it with a generated driver that reads
 * wire-format JSON arguments (see ./spec.ts), calls the user's code and prints
 * the answer after RESULT_MARKER. Anything printed before the marker is the
 * user's own debug output.
 *
 * Python and JavaScript drivers are generic interpreters of the embedded
 * signature; Java and C++ drivers are generated per signature (static types).
 *
 * This module is pure (no server-only imports) so it can be unit-tested.
 */
import type { Language } from "@/app/generated/prisma/enums";
import {
  elementType,
  isClassSig,
  isRoundtripSig,
  typesUsed,
  usesGraphNode,
  usesRandomNode,
  validateSigInput,
  type ClassSig,
  type FunctionSig,
  type Param,
  type ProblemSig,
  type RoundtripSig,
} from "./spec";

export const RESULT_MARKER = "<<<CF_RESULT>>>";

/** Lines the prelude adds before the user's code, per language (for remapping error line numbers). */
export const PRELUDE_LINES: Record<Language, number> = { PYTHON: 1, JAVA: 0, CPP: 0, JAVASCRIPT: 0 };

const PY_PRELUDE =
  "from __future__ import annotations; import sys, math, string, re, collections, heapq, bisect, itertools, functools; " +
  "from typing import *; from collections import *; from heapq import *; from bisect import *; from itertools import *; from functools import *";

export function buildProgram(mode: "FUNCTION" | "STDIN_STDOUT", spec: ProblemSig | null, language: Language, code: string) {
  if (mode !== "FUNCTION" || !spec) return code;
  switch (language) {
    case "PYTHON":
      return PY_PRELUDE + "\n" + code + "\n\n" + pythonDriver(spec);
    case "JAVASCRIPT":
      return code + "\n\n" + jsDriver(spec);
    case "JAVA":
      // Imports share the user's first line so compiler line numbers still match.
      return "import java.util.*; import java.io.*; import java.util.function.*; import java.util.stream.*; " + code + "\n\n" + javaDriver(spec);
    case "CPP":
      return cppPrelude(spec) + '#line 1 "solution.cpp"\n' + code + "\n\n" + cppDriver(spec);
  }
}

/** Shifts "line N" references in error output back to the user's own line numbers. */
export function remapErrorLines(language: Language, text: string) {
  const offset = PRELUDE_LINES[language];
  if (!offset || !text) return text;
  return text.replace(/(File "main\.py", line )(\d+)/g, (_m, pre, n) => `${pre}${Math.max(1, Number(n) - offset)}`);
}

/** Splits a FUNCTION-mode run's stdout into the user's own prints and the returned value. */
export function splitFunctionOutput(stdout: string): { userOutput: string; result: string | null } {
  const marker = "\n" + RESULT_MARKER + "\n";
  const idx = stdout.lastIndexOf(marker);
  if (idx < 0) return { userOutput: stdout, result: null };
  return { userOutput: stdout.slice(0, idx), result: stdout.slice(idx + marker.length) };
}

export function validateFunctionInput(spec: ProblemSig, input: string) {
  return validateSigInput(spec, input);
}

// ===========================================================================
// Python (generic driver)
// ===========================================================================
function pythonDriver(spec: ProblemSig) {
  const randomNode = usesRandomNode(spec);
  const graphNode = usesGraphNode(spec);
  return `# ---- CodeForge driver (do not edit) ----
import json as _cf_json, sys as _cf_sys
from collections import deque as _cf_deque
_cf_sys.setrecursionlimit(200000)
if 'ListNode' not in globals():
    class ListNode:
        def __init__(self, val=0, next=None):
            self.val = val
            self.next = next
if 'TreeNode' not in globals():
    class TreeNode:
        def __init__(self, val=0, left=None, right=None):
            self.val = val
            self.left = left
            self.right = right
${
  randomNode
    ? `if 'Node' not in globals():
    class Node:
        def __init__(self, x, next=None, random=None):
            self.val = int(x)
            self.next = next
            self.random = random
`
    : graphNode
      ? `if 'Node' not in globals():
    class Node:
        def __init__(self, val=0, neighbors=None):
            self.val = val
            self.neighbors = neighbors if neighbors is not None else []
`
      : ""
}_CF_SPEC = _cf_json.loads(${JSON.stringify(JSON.stringify(spec))})
_CF_LIMIT = 200000
_cf_orig = set()
def _cf_elem(t):
    return t[:-2] if t.endswith('[]') else t[5:-1]
def _cf_list(vals):
    d = ListNode(0); c = d
    for v in vals:
        c.next = ListNode(v); c = c.next
    return d.next
def _cf_tree(a):
    if not a or a[0] is None: return None
    root = TreeNode(a[0]); q = _cf_deque([root]); i = 1
    while q and i < len(a):
        n = q.popleft()
        if i < len(a) and a[i] is not None:
            n.left = TreeNode(a[i]); q.append(n.left)
        i += 1
        if i < len(a) and a[i] is not None:
            n.right = TreeNode(a[i]); q.append(n.right)
        i += 1
    return root
def _cf_find(root, val):
    q = _cf_deque([root] if root else [])
    while q:
        n = q.popleft()
        if n.val == val: return n
        if n.left: q.append(n.left)
        if n.right: q.append(n.right)
    return None
def _cf_in(v, t):
    if t in ('int', 'long', 'uint32', 'boolean', 'string', 'char'): return v
    if t == 'double': return float(v)
    if t == 'ListNode': return _cf_list(v)
    if t == 'ListNode[]': return [_cf_list(x) for x in v]
    if t == 'TreeNode': return _cf_tree(v)
    if t == 'ListNodeCycle':
        h = _cf_list(v[0])
        if v[1] >= 0 and h is not None:
            tail = h; target = None; i = 0
            while True:
                if i == v[1]: target = tail
                if tail.next is None: break
                tail = tail.next; i += 1
            tail.next = target
        return h
    if t == 'RandomList':
        nodes = [Node(p[0]) for p in v]
        for i, p in enumerate(v):
            if i + 1 < len(nodes): nodes[i].next = nodes[i + 1]
            if p[1] is not None: nodes[i].random = nodes[p[1]]
        for n in nodes: _cf_orig.add(id(n))
        return nodes[0] if nodes else None
    if t == 'GraphNode':
        nodes = [Node(i + 1) for i in range(len(v))]
        for i, adj in enumerate(v): nodes[i].neighbors = [nodes[j - 1] for j in adj]
        for n in nodes: _cf_orig.add(id(n))
        return nodes[0] if nodes else None
    inner = _cf_elem(t)
    return [_cf_in(x, inner) for x in v]
def _cf_q(s):
    return _cf_json.dumps(s, ensure_ascii=False)
def _cf_s(v, t):
    if t in ('int', 'long'): return 'null' if v is None else str(int(v))
    if t == 'uint32': return str(int(v) & 0xFFFFFFFF)
    if t == 'double': return 'null' if v is None else '%.5f' % v
    if t == 'boolean': return 'true' if v else 'false'
    if t in ('string', 'char'): return 'null' if v is None else _cf_q(v)
    if t == 'ListNode':
        out = []
        while v is not None:
            out.append(str(v.val)); v = v.next
            if len(out) > _CF_LIMIT: return _cf_q('OUTPUT_LIST_HAS_A_CYCLE')
        return '[' + ','.join(out) + ']'
    if t == 'TreeNode':
        if v is None: return '[]'
        out = []; q = _cf_deque([v])
        while q:
            n = q.popleft()
            if n is None: out.append('null'); continue
            out.append(str(n.val)); q.append(n.left); q.append(n.right)
            if len(out) > 4 * _CF_LIMIT: return _cf_q('OUTPUT_TREE_TOO_LARGE')
        while out and out[-1] == 'null': out.pop()
        return '[' + ','.join(out) + ']'
    if t == 'RandomList':
        nodes = []; idx = {}
        while v is not None:
            if id(v) in _cf_orig: return _cf_q('NOT_A_DEEP_COPY')
            idx[id(v)] = len(nodes); nodes.append(v); v = v.next
            if len(nodes) > _CF_LIMIT: return _cf_q('OUTPUT_LIST_HAS_A_CYCLE')
        parts = []
        for n in nodes:
            r = n.random
            if r is not None and id(r) not in idx: return _cf_q('RANDOM_POINTS_OUTSIDE_THE_COPY')
            parts.append('[%d,%s]' % (n.val, 'null' if r is None else idx[id(r)]))
        return '[' + ','.join(parts) + ']'
    if t == 'GraphNode':
        if v is None: return '[]'
        seen = {id(v): v}; q = _cf_deque([v]); byval = {}
        while q:
            n = q.popleft()
            if id(n) in _cf_orig: return _cf_q('NOT_A_DEEP_COPY')
            byval[n.val] = n
            for m in n.neighbors:
                if id(m) not in seen: seen[id(m)] = m; q.append(m)
        return '[' + ','.join('[' + ','.join(str(m.val) for m in byval[k].neighbors) + ']' for k in sorted(byval)) + ']'
    if v is None: return 'null'
    inner = _cf_elem(t)
    return '[' + ','.join(_cf_s(x, inner) for x in v) + ']'
def _cf_main():
    L = [l for l in _cf_sys.stdin.read().split('\\n') if l.strip() != '']
    spec = _CF_SPEC; kind = spec.get('kind', 'function')
    if kind == 'class':
        ops = _cf_json.loads(L[0]); args = _cf_json.loads(L[1])
        cls = globals()[spec['className']]; meth = {m['name']: m for m in spec['methods']}
        obj = None; out = []
        for op, a in zip(ops, args):
            if op == spec['className']:
                obj = cls(*[_cf_in(x, p['type']) for x, p in zip(a, spec['constructorParams'])]); out.append('null')
            else:
                m = meth[op]
                r = getattr(obj, op)(*[_cf_in(x, p['type']) for x, p in zip(a, m['params'])])
                out.append('null' if m['returnType'] == 'void' else _cf_s(r, m['returnType']))
        res = '[' + ','.join(out) + ']'
    elif kind == 'roundtrip':
        cls = globals()[spec['className']]
        v = _cf_in(_cf_json.loads(L[0]), spec['valueType'])
        enc = getattr(cls(), spec['encode'])(v)
        if not isinstance(enc, str): res = _cf_q('ENCODE_MUST_RETURN_A_STRING')
        else: res = _cf_s(getattr(cls(), spec['decode'])(enc), spec['valueType'])
    else:
        vals = []; tree = None
        for i, p in enumerate(spec['params']):
            w = _cf_json.loads(L[i])
            if p['type'] == 'TreeNodeRef':
                vals.append(_cf_find(tree, w))
            else:
                x = _cf_in(w, p['type']); vals.append(x)
                if p['type'] == 'TreeNode' and tree is None: tree = x
        r = getattr(Solution(), spec['name'])(*vals)
        if spec['returnType'] == 'void':
            k = spec['outputParam']; res = _cf_s(vals[k], spec['params'][k]['type'])
        else:
            res = _cf_s(r, spec['returnType'])
    _cf_sys.stdout.write('\\n${RESULT_MARKER}\\n' + res + '\\n')
_cf_main()
`;
}

// ===========================================================================
// JavaScript (generic driver)
// ===========================================================================
function jsDriver(spec: ProblemSig) {
  const randomNode = usesRandomNode(spec);
  const graphNode = usesGraphNode(spec);
  const names = isClassSig(spec) ? spec.className : isRoundtripSig(spec) ? spec.className : "Solution";
  return `// ---- CodeForge driver (do not edit) ----
if (typeof ListNode === "undefined") globalThis.ListNode = function ListNode(val, next) { this.val = val === undefined ? 0 : val; this.next = next === undefined ? null : next; };
if (typeof TreeNode === "undefined") globalThis.TreeNode = function TreeNode(val, left, right) { this.val = val === undefined ? 0 : val; this.left = left === undefined ? null : left; this.right = right === undefined ? null : right; };
${
  randomNode
    ? `if (typeof Node === "undefined") globalThis.Node = function Node(val, next, random) { this.val = val; this.next = next === undefined ? null : next; this.random = random === undefined ? null : random; };\n`
    : graphNode
      ? `if (typeof Node === "undefined") globalThis.Node = function Node(val, neighbors) { this.val = val === undefined ? 0 : val; this.neighbors = neighbors === undefined ? [] : neighbors; };\n`
      : ""
}(() => {
  const SPEC = ${JSON.stringify(spec)};
  const CLS = ${names};
  const LIMIT = 200000;
  const orig = new Set();
  const elem = (t) => (t.endsWith("[]") ? t.slice(0, -2) : t.slice(5, -1));
  const mkList = (vals) => { const d = new ListNode(0); let c = d; for (const v of vals) { c.next = new ListNode(v); c = c.next; } return d.next; };
  const mkTree = (a) => {
    if (!a.length || a[0] === null) return null;
    const root = new TreeNode(a[0]); const q = [root]; let h = 0, i = 1;
    while (h < q.length && i < a.length) {
      const n = q[h++];
      if (i < a.length && a[i] !== null) { n.left = new TreeNode(a[i]); q.push(n.left); } i++;
      if (i < a.length && a[i] !== null) { n.right = new TreeNode(a[i]); q.push(n.right); } i++;
    }
    return root;
  };
  const find = (root, val) => { const q = root ? [root] : []; for (let h = 0; h < q.length; h++) { const n = q[h]; if (n.val === val) return n; if (n.left) q.push(n.left); if (n.right) q.push(n.right); } return null; };
  const IN = (v, t) => {
    switch (t) {
      case "int": case "long": case "uint32": case "boolean": case "string": case "char": case "double": return v;
      case "ListNode": return mkList(v);
      case "ListNode[]": return v.map(mkList);
      case "TreeNode": return mkTree(v);
      case "ListNodeCycle": {
        const h = mkList(v[0]);
        if (v[1] >= 0 && h) { let tail = h, target = null, i = 0; for (;;) { if (i === v[1]) target = tail; if (!tail.next) break; tail = tail.next; i++; } tail.next = target; }
        return h;
      }
      case "RandomList": {
        const nodes = v.map((p) => new Node(p[0], null, null));
        v.forEach((p, i) => { if (i + 1 < nodes.length) nodes[i].next = nodes[i + 1]; if (p[1] !== null) nodes[i].random = nodes[p[1]]; });
        nodes.forEach((n) => orig.add(n));
        return nodes.length ? nodes[0] : null;
      }
      case "GraphNode": {
        const nodes = v.map((_, i) => new Node(i + 1, []));
        v.forEach((adj, i) => { nodes[i].neighbors = adj.map((j) => nodes[j - 1]); });
        nodes.forEach((n) => orig.add(n));
        return nodes.length ? nodes[0] : null;
      }
      default: return v.map((x) => IN(x, elem(t)));
    }
  };
  const Q = (s) => JSON.stringify(s);
  const S = (v, t) => {
    switch (t) {
      case "int": case "long": return v === null || v === undefined ? "null" : String(Math.trunc(Number(v)));
      case "uint32": return String(Number(v) >>> 0);
      case "double": return v === null || v === undefined ? "null" : Number(v).toFixed(5);
      case "boolean": return v ? "true" : "false";
      case "string": case "char": return v === null || v === undefined ? "null" : Q(String(v));
      case "ListNode": { const out = []; while (v) { out.push(String(v.val)); v = v.next; if (out.length > LIMIT) return Q("OUTPUT_LIST_HAS_A_CYCLE"); } return "[" + out.join(",") + "]"; }
      case "TreeNode": {
        if (!v) return "[]";
        const out = []; const q = [v];
        for (let h = 0; h < q.length; h++) { const n = q[h]; if (!n) { out.push("null"); continue; } out.push(String(n.val)); q.push(n.left || null, n.right || null); if (out.length > 4 * LIMIT) return Q("OUTPUT_TREE_TOO_LARGE"); }
        while (out.length && out[out.length - 1] === "null") out.pop();
        return "[" + out.join(",") + "]";
      }
      case "RandomList": {
        const nodes = []; const idx = new Map();
        while (v) { if (orig.has(v)) return Q("NOT_A_DEEP_COPY"); idx.set(v, nodes.length); nodes.push(v); v = v.next; if (nodes.length > LIMIT) return Q("OUTPUT_LIST_HAS_A_CYCLE"); }
        const parts = [];
        for (const n of nodes) { const r = n.random; if (r && !idx.has(r)) return Q("RANDOM_POINTS_OUTSIDE_THE_COPY"); parts.push("[" + n.val + "," + (r ? idx.get(r) : "null") + "]"); }
        return "[" + parts.join(",") + "]";
      }
      case "GraphNode": {
        if (!v) return "[]";
        const seen = new Set([v]); const q = [v]; const byVal = new Map();
        for (let h = 0; h < q.length; h++) { const n = q[h]; if (orig.has(n)) return Q("NOT_A_DEEP_COPY"); byVal.set(n.val, n); for (const m of n.neighbors) if (!seen.has(m)) { seen.add(m); q.push(m); } }
        return "[" + [...byVal.keys()].sort((a, b) => a - b).map((k) => "[" + byVal.get(k).neighbors.map((m) => m.val).join(",") + "]").join(",") + "]";
      }
      default: return v === null || v === undefined ? "null" : "[" + Array.from(v).map((x) => S(x, elem(t))).join(",") + "]";
    }
  };
  const L = require("fs").readFileSync(0, "utf8").split("\\n").filter((l) => l.trim() !== "");
  let res;
  if (SPEC.kind === "class") {
    const ops = JSON.parse(L[0]); const args = JSON.parse(L[1]); const out = []; let obj = null;
    const meth = Object.fromEntries(SPEC.methods.map((m) => [m.name, m]));
    ops.forEach((op, i) => {
      const a = args[i];
      if (op === SPEC.className) { obj = new CLS(...a.map((x, j) => IN(x, SPEC.constructorParams[j].type))); out.push("null"); }
      else { const m = meth[op]; const r = obj[op](...a.map((x, j) => IN(x, m.params[j].type))); out.push(m.returnType === "void" ? "null" : S(r, m.returnType)); }
    });
    res = "[" + out.join(",") + "]";
  } else if (SPEC.kind === "roundtrip") {
    const v = IN(JSON.parse(L[0]), SPEC.valueType);
    const enc = new CLS()[SPEC.encode](v);
    res = typeof enc !== "string" ? Q("ENCODE_MUST_RETURN_A_STRING") : S(new CLS()[SPEC.decode](enc), SPEC.valueType);
  } else {
    const vals = []; let tree = null;
    SPEC.params.forEach((p, i) => {
      const w = JSON.parse(L[i]);
      if (p.type === "TreeNodeRef") vals.push(find(tree, w));
      else { const x = IN(w, p.type); vals.push(x); if (p.type === "TreeNode" && tree === null) tree = x; }
    });
    const r = new CLS()[SPEC.name](...vals);
    res = SPEC.returnType === "void" ? S(vals[SPEC.outputParam], SPEC.params[SPEC.outputParam].type) : S(r, SPEC.returnType);
  }
  process.stdout.write("\\n${RESULT_MARKER}\\n" + res + "\\n");
})();
`;
}

// ===========================================================================
// Java (generated driver)
// ===========================================================================
export const JAVA_TYPES: Record<string, string> = {
  int: "int",
  long: "long",
  uint32: "int",
  double: "double",
  boolean: "boolean",
  string: "String",
  char: "char",
  "int[]": "int[]",
  "long[]": "long[]",
  "double[]": "double[]",
  "boolean[]": "boolean[]",
  "string[]": "String[]",
  "char[]": "char[]",
  "int[][]": "int[][]",
  "string[][]": "String[][]",
  "char[][]": "char[][]",
  "list<int>": "List<Integer>",
  "list<long>": "List<Long>",
  "list<double>": "List<Double>",
  "list<boolean>": "List<Boolean>",
  "list<string>": "List<String>",
  "list<list<int>>": "List<List<Integer>>",
  "list<list<string>>": "List<List<String>>",
  ListNode: "ListNode",
  "ListNode[]": "ListNode[]",
  TreeNode: "TreeNode",
  TreeNodeRef: "TreeNode",
  ListNodeCycle: "ListNode",
  RandomList: "Node",
  GraphNode: "Node",
  void: "void",
};
const JAVA_BOX: Record<string, string> = { int: "Integer", long: "Long", uint32: "Integer", double: "Double", boolean: "Boolean", char: "Character" };
const jcast = (t: string) => JAVA_BOX[t] ?? JAVA_TYPES[t];
const jq = (s: string) => JSON.stringify(s);

function javaRuntime(spec: ProblemSig) {
  const used = typesUsed(spec);
  const hasList = used.has("ListNode") || used.has("ListNode[]") || used.has("ListNodeCycle");
  const hasTree = used.has("TreeNode") || used.has("TreeNodeRef");
  const random = used.has("RandomList");
  const graph = used.has("GraphNode");
  const inCases = [
    hasList &&
      `case "ListNode": { ListNode d = new ListNode(0), c = d; for (Object x : list(w)) { c.next = new ListNode(Integer.parseInt(tok(x))); c = c.next; } return d.next; }
            case "ListNode[]": { List<Object> l = list(w); ListNode[] a = new ListNode[l.size()]; for (int i = 0; i < a.length; i++) a[i] = (ListNode) C(l.get(i), "ListNode"); return a; }
            case "ListNodeCycle": { List<Object> p = list(w); ListNode h = (ListNode) C(p.get(0), "ListNode"); int pos = Integer.parseInt(tok(p.get(1))); if (pos >= 0 && h != null) { ListNode tail = h, target = null; int i = 0; while (true) { if (i == pos) target = tail; if (tail.next == null) break; tail = tail.next; i++; } tail.next = target; } return h; }`,
    hasTree &&
      `case "TreeNode": { List<Object> a = list(w); if (a.isEmpty() || tok(a.get(0)).equals("null")) return null; TreeNode root = new TreeNode(Integer.parseInt(tok(a.get(0)))); ArrayDeque<TreeNode> q = new ArrayDeque<>(); q.add(root); int i = 1;
                while (!q.isEmpty() && i < a.size()) { TreeNode n = q.poll();
                    if (i < a.size() && !(a.get(i) instanceof CfTok && tok(a.get(i)).equals("null"))) { n.left = new TreeNode(Integer.parseInt(tok(a.get(i)))); q.add(n.left); } i++;
                    if (i < a.size() && !(a.get(i) instanceof CfTok && tok(a.get(i)).equals("null"))) { n.right = new TreeNode(Integer.parseInt(tok(a.get(i)))); q.add(n.right); } i++; }
                return root; }`,
    random &&
      `case "RandomList": { List<Object> l = list(w); Node[] nodes = new Node[l.size()]; for (int i = 0; i < nodes.length; i++) nodes[i] = new Node(Integer.parseInt(tok(list(l.get(i)).get(0))));
                for (int i = 0; i < nodes.length; i++) { if (i + 1 < nodes.length) nodes[i].next = nodes[i + 1]; String r = tok(list(l.get(i)).get(1)); if (!r.equals("null")) nodes[i].random = nodes[Integer.parseInt(r)]; ORIG.put(nodes[i], true); }
                return nodes.length == 0 ? null : nodes[0]; }`,
    graph &&
      `case "GraphNode": { List<Object> l = list(w); Node[] nodes = new Node[l.size()]; for (int i = 0; i < nodes.length; i++) nodes[i] = new Node(i + 1);
                for (int i = 0; i < nodes.length; i++) { for (Object j : list(l.get(i))) nodes[i].neighbors.add(nodes[Integer.parseInt(tok(j)) - 1]); ORIG.put(nodes[i], true); }
                return nodes.length == 0 ? null : nodes[0]; }`,
  ]
    .filter(Boolean)
    .join("\n            ");
  const outCases = [
    hasList &&
      `case "ListNode": { StringBuilder o = new StringBuilder("["); ListNode n = (ListNode) v; int k = 0; while (n != null) { if (k++ > 0) o.append(','); o.append(n.val); n = n.next; if (k > LIMIT) return q("OUTPUT_LIST_HAS_A_CYCLE"); } return o.append(']').toString(); }
            case "ListNode[]": { ListNode[] a = (ListNode[]) v; StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(F(a[i], "ListNode")); } return o.append(']').toString(); }`,
    hasTree &&
      `case "TreeNode": { ArrayList<String> out = new ArrayList<>(); ArrayDeque<Object> qu = new ArrayDeque<>(); qu.add(v); Object NUL = new Object();
                while (!qu.isEmpty()) { Object x = qu.poll(); if (x == NUL) { out.add("null"); continue; } TreeNode n = (TreeNode) x; out.add(String.valueOf(n.val)); qu.add(n.left == null ? NUL : n.left); qu.add(n.right == null ? NUL : n.right); if (out.size() > 4 * LIMIT) return q("OUTPUT_TREE_TOO_LARGE"); }
                while (!out.isEmpty() && out.get(out.size() - 1).equals("null")) out.remove(out.size() - 1); return "[" + String.join(",", out) + "]"; }`,
    random &&
      `case "RandomList": { ArrayList<Node> nodes = new ArrayList<>(); IdentityHashMap<Node, Integer> idx = new IdentityHashMap<>(); Node n = (Node) v;
                while (n != null) { if (ORIG.containsKey(n)) return q("NOT_A_DEEP_COPY"); idx.put(n, nodes.size()); nodes.add(n); n = n.next; if (nodes.size() > LIMIT) return q("OUTPUT_LIST_HAS_A_CYCLE"); }
                StringBuilder o = new StringBuilder("["); for (int i = 0; i < nodes.size(); i++) { Node x = nodes.get(i); if (x.random != null && !idx.containsKey(x.random)) return q("RANDOM_POINTS_OUTSIDE_THE_COPY"); if (i > 0) o.append(','); o.append('[').append(x.val).append(',').append(x.random == null ? "null" : String.valueOf(idx.get(x.random))).append(']'); }
                return o.append(']').toString(); }`,
    graph &&
      `case "GraphNode": { Node s = (Node) v; IdentityHashMap<Node, Boolean> seen = new IdentityHashMap<>(); ArrayDeque<Node> qu = new ArrayDeque<>(); TreeMap<Integer, Node> byVal = new TreeMap<>(); seen.put(s, true); qu.add(s);
                while (!qu.isEmpty()) { Node n = qu.poll(); if (ORIG.containsKey(n)) return q("NOT_A_DEEP_COPY"); byVal.put(n.val, n); for (Node m : n.neighbors) if (!seen.containsKey(m)) { seen.put(m, true); qu.add(m); } }
                StringBuilder o = new StringBuilder("["); boolean first = true; for (Node n : byVal.values()) { if (!first) o.append(','); first = false; o.append('['); for (int i = 0; i < n.neighbors.size(); i++) { if (i > 0) o.append(','); o.append(n.neighbors.get(i).val); } o.append(']'); }
                return o.append(']').toString(); }`,
  ]
    .filter(Boolean)
    .join("\n            ");

  return `    static final class CfTok { final String t; CfTok(String t) { this.t = t; } }
    static final int LIMIT = 200000;
    static final IdentityHashMap<Object, Boolean> ORIG = new IdentityHashMap<>();
    static String S; static int P;
    static Object parse(String s) { S = s; P = 0; return val(); }
    static void ws() { while (P < S.length() && Character.isWhitespace(S.charAt(P))) P++; }
    static Object val() {
        ws();
        char c = S.charAt(P);
        if (c == '[') {
            P++;
            ArrayList<Object> l = new ArrayList<>();
            ws();
            if (S.charAt(P) == ']') { P++; return l; }
            while (true) { l.add(val()); ws(); char d = S.charAt(P++); if (d == ']') return l; }
        }
        if (c == '"') {
            P++;
            StringBuilder b = new StringBuilder();
            while (true) {
                char d = S.charAt(P++);
                if (d == '"') break;
                if (d == '\\\\') {
                    char e = S.charAt(P++);
                    switch (e) {
                        case 'n': b.append('\\n'); break;
                        case 't': b.append('\\t'); break;
                        case 'r': b.append('\\r'); break;
                        case 'b': b.append('\\b'); break;
                        case 'f': b.append('\\f'); break;
                        case 'u': b.append((char) Integer.parseInt(S.substring(P, P + 4), 16)); P += 4; break;
                        default: b.append(e);
                    }
                } else b.append(d);
            }
            return b.toString();
        }
        int st = P;
        while (P < S.length() && S.charAt(P) != ',' && S.charAt(P) != ']' && !Character.isWhitespace(S.charAt(P))) P++;
        return new CfTok(S.substring(st, P));
    }
    static String tok(Object o) { return o instanceof CfTok ? ((CfTok) o).t : (String) o; }
    @SuppressWarnings("unchecked") static List<Object> list(Object o) { return (List<Object>) o; }
    static String elem(String t) { return t.endsWith("[]") ? t.substring(0, t.length() - 2) : t.substring(5, t.length() - 1); }
    static Object C(Object w, String t) {
        switch (t) {
            case "int": return Integer.parseInt(tok(w));
            case "long": return Long.parseLong(tok(w));
            case "uint32": return (int) Long.parseLong(tok(w));
            case "double": return Double.parseDouble(tok(w));
            case "boolean": return tok(w).equals("true");
            case "string": return (String) w;
            case "char": return ((String) w).charAt(0);
            case "int[]": { List<Object> l = list(w); int[] a = new int[l.size()]; for (int i = 0; i < a.length; i++) a[i] = Integer.parseInt(tok(l.get(i))); return a; }
            case "long[]": { List<Object> l = list(w); long[] a = new long[l.size()]; for (int i = 0; i < a.length; i++) a[i] = Long.parseLong(tok(l.get(i))); return a; }
            case "double[]": { List<Object> l = list(w); double[] a = new double[l.size()]; for (int i = 0; i < a.length; i++) a[i] = Double.parseDouble(tok(l.get(i))); return a; }
            case "boolean[]": { List<Object> l = list(w); boolean[] a = new boolean[l.size()]; for (int i = 0; i < a.length; i++) a[i] = tok(l.get(i)).equals("true"); return a; }
            case "char[]": { List<Object> l = list(w); char[] a = new char[l.size()]; for (int i = 0; i < a.length; i++) a[i] = ((String) l.get(i)).charAt(0); return a; }
            case "string[]": { List<Object> l = list(w); String[] a = new String[l.size()]; for (int i = 0; i < a.length; i++) a[i] = (String) l.get(i); return a; }
            case "int[][]": { List<Object> l = list(w); int[][] a = new int[l.size()][]; for (int i = 0; i < a.length; i++) a[i] = (int[]) C(l.get(i), "int[]"); return a; }
            case "char[][]": { List<Object> l = list(w); char[][] a = new char[l.size()][]; for (int i = 0; i < a.length; i++) a[i] = (char[]) C(l.get(i), "char[]"); return a; }
            case "string[][]": { List<Object> l = list(w); String[][] a = new String[l.size()][]; for (int i = 0; i < a.length; i++) a[i] = (String[]) C(l.get(i), "string[]"); return a; }
            ${inCases}
            default: { String inner = elem(t); ArrayList<Object> r = new ArrayList<>(); for (Object x : list(w)) r.add(C(x, inner)); return r; }
        }
    }
    static String q(String s) {
        StringBuilder o = new StringBuilder("\\"");
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '"': o.append("\\\\\\""); break;
                case '\\\\': o.append("\\\\\\\\"); break;
                case '\\n': o.append("\\\\n"); break;
                case '\\r': o.append("\\\\r"); break;
                case '\\t': o.append("\\\\t"); break;
                case '\\b': o.append("\\\\b"); break;
                case '\\f': o.append("\\\\f"); break;
                default: if (c < 0x20) o.append(String.format("\\\\u%04x", (int) c)); else o.append(c);
            }
        }
        return o.append('"').toString();
    }
    static String F(Object v, String t) {
        if (v == null) return (t.equals("TreeNode") || t.equals("ListNode") || t.equals("RandomList") || t.equals("GraphNode")) ? "[]" : "null";
        switch (t) {
            case "int": case "long": return String.valueOf(v);
            case "uint32": return Integer.toUnsignedString((Integer) v);
            case "double": return String.format(java.util.Locale.ROOT, "%.5f", (Double) v);
            case "boolean": return ((Boolean) v) ? "true" : "false";
            case "string": return q((String) v);
            case "char": return q(String.valueOf((Character) v));
            case "int[]": { int[] a = (int[]) v; StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(a[i]); } return o.append(']').toString(); }
            case "long[]": { long[] a = (long[]) v; StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(a[i]); } return o.append(']').toString(); }
            case "double[]": { double[] a = (double[]) v; StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(F(a[i], "double")); } return o.append(']').toString(); }
            case "boolean[]": { boolean[] a = (boolean[]) v; StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(a[i] ? "true" : "false"); } return o.append(']').toString(); }
            case "char[]": { char[] a = (char[]) v; StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(q(String.valueOf(a[i]))); } return o.append(']').toString(); }
            case "string[]": case "int[][]": case "char[][]": case "string[][]": { Object[] a = (Object[]) v; String inner = elem(t); StringBuilder o = new StringBuilder("["); for (int i = 0; i < a.length; i++) { if (i > 0) o.append(','); o.append(F(a[i], inner)); } return o.append(']').toString(); }
            ${outCases}
            default: { List<?> l = (List<?>) v; String inner = elem(t); StringBuilder o = new StringBuilder("["); for (int i = 0; i < l.size(); i++) { if (i > 0) o.append(','); o.append(F(l.get(i), inner)); } return o.append(']').toString(); }
        }
    }
${
  hasTree
    ? `    static TreeNode findNode(TreeNode root, int val) { ArrayDeque<TreeNode> qu = new ArrayDeque<>(); if (root != null) qu.add(root); while (!qu.isEmpty()) { TreeNode n = qu.poll(); if (n.val == val) return n; if (n.left != null) qu.add(n.left); if (n.right != null) qu.add(n.right); } return null; }\n`
    : ""
}    static ArrayList<String> readLines() throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in, java.nio.charset.StandardCharsets.UTF_8));
        ArrayList<String> ls = new ArrayList<>();
        String line;
        while ((line = br.readLine()) != null) if (!line.trim().isEmpty()) ls.add(line);
        return ls;
    }
    static void emit(String res) { System.out.print("\\n${RESULT_MARKER}\\n" + res + "\\n"); System.out.flush(); }`;
}

function javaClasses(spec: ProblemSig) {
  const used = typesUsed(spec);
  const out: string[] = [];
  if (used.has("ListNode") || used.has("ListNode[]") || used.has("ListNodeCycle")) {
    out.push("class ListNode { int val; ListNode next; ListNode() {} ListNode(int val) { this.val = val; } ListNode(int val, ListNode next) { this.val = val; this.next = next; } }");
  }
  if (used.has("TreeNode") || used.has("TreeNodeRef")) {
    out.push(
      "class TreeNode { int val; TreeNode left; TreeNode right; TreeNode() {} TreeNode(int val) { this.val = val; } TreeNode(int val, TreeNode left, TreeNode right) { this.val = val; this.left = left; this.right = right; } }",
    );
  }
  if (used.has("RandomList")) out.push("class Node { int val; Node next; Node random; public Node(int val) { this.val = val; this.next = null; this.random = null; } }");
  if (used.has("GraphNode")) {
    out.push(
      "class Node { public int val; public List<Node> neighbors; public Node() { val = 0; neighbors = new ArrayList<Node>(); } public Node(int _val) { val = _val; neighbors = new ArrayList<Node>(); } public Node(int _val, ArrayList<Node> _neighbors) { val = _val; neighbors = _neighbors; } }",
    );
  }
  return out.join("\n");
}

const javaArg = (p: Param, src: string) => `(${jcast(p.type)}) C(${src}, ${jq(p.type)})`;

function javaFunctionMain(sig: FunctionSig) {
  const lines: string[] = [];
  let treeVar: string | null = null;
  sig.params.forEach((p, i) => {
    if (p.type === "TreeNodeRef") {
      lines.push(`        TreeNode a${i} = findNode(${treeVar ?? "null"}, Integer.parseInt(tok(parse(ls.get(${i})))));`);
    } else {
      lines.push(`        ${JAVA_TYPES[p.type]} a${i} = ${javaArg(p, `parse(ls.get(${i}))`)};`);
      if (p.type === "TreeNode" && !treeVar) treeVar = `a${i}`;
    }
  });
  const call = `new Solution().${sig.name}(${sig.params.map((_, i) => `a${i}`).join(", ")})`;
  if (sig.returnType === "void") {
    const k = sig.outputParam ?? 0;
    lines.push(`        ${call};`, `        emit(F(a${k}, ${jq(sig.params[k].type)}));`);
  } else {
    lines.push(`        ${JAVA_TYPES[sig.returnType]} r = ${call};`, `        emit(F(r, ${jq(sig.returnType)}));`);
  }
  return lines.join("\n");
}

function javaClassMain(sig: ClassSig) {
  const cases = [
    `                case ${jq(sig.className)}: obj = new ${sig.className}(${sig.constructorParams.map((p, j) => javaArg(p, `a.get(${j})`)).join(", ")}); out.append("null"); break;`,
    ...sig.methods.map((m) => {
      const call = `obj.${m.name}(${m.params.map((p, j) => javaArg(p, `a.get(${j})`)).join(", ")})`;
      return m.returnType === "void"
        ? `                case ${jq(m.name)}: ${call}; out.append("null"); break;`
        : `                case ${jq(m.name)}: out.append(F(${call}, ${jq(m.returnType)})); break;`;
    }),
  ];
  return `        List<Object> ops = list(parse(ls.get(0))); List<Object> args = list(parse(ls.get(1)));
        ${sig.className} obj = null; StringBuilder out = new StringBuilder("[");
        for (int i = 0; i < ops.size(); i++) {
            String op = (String) ops.get(i); List<Object> a = list(args.get(i));
            if (i > 0) out.append(',');
            switch (op) {
${cases.join("\n")}
                default: throw new RuntimeException("Unknown operation " + op);
            }
        }
        emit(out.append(']').toString());`;
}

function javaRoundtripMain(sig: RoundtripSig) {
  return `        ${JAVA_TYPES[sig.valueType]} v = (${jcast(sig.valueType)}) C(parse(ls.get(0)), ${jq(sig.valueType)});
        Object enc = new ${sig.className}().${sig.encode}(v);
        if (!(enc instanceof String)) { emit(q("ENCODE_MUST_RETURN_A_STRING")); return; }
        emit(F(new ${sig.className}().${sig.decode}((String) enc), ${jq(sig.valueType)}));`;
}

function javaDriver(spec: ProblemSig) {
  const main = isClassSig(spec) ? javaClassMain(spec) : isRoundtripSig(spec) ? javaRoundtripMain(spec) : javaFunctionMain(spec as FunctionSig);
  return `// ---- CodeForge driver (do not edit) ----
${javaClasses(spec)}
public class Main {
${javaRuntime(spec)}
    @SuppressWarnings("unchecked")
    public static void main(String[] cfArgs) throws Exception {
        ArrayList<String> ls = readLines();
${main}
    }
}
`;
}

// ===========================================================================
// C++ (generated driver)
// ===========================================================================
export const CPP_TYPES: Record<string, string> = {
  int: "int",
  long: "long long",
  uint32: "uint32_t",
  double: "double",
  boolean: "bool",
  string: "string",
  char: "char",
  ListNode: "ListNode*",
  "ListNode[]": "vector<ListNode*>",
  TreeNode: "TreeNode*",
  TreeNodeRef: "TreeNode*",
  ListNodeCycle: "ListNode*",
  RandomList: "Node*",
  GraphNode: "Node*",
  void: "void",
};
export function cppType(t: string): string {
  if (CPP_TYPES[t]) return CPP_TYPES[t];
  const e = elementType(t);
  if (!e) throw new Error(`Unknown type ${t}`);
  const inner = cppType(e);
  return `vector<${inner}>`;
}

const CPP_IN: Record<string, string> = {
  int: "in_int",
  long: "in_long",
  uint32: "in_uint",
  double: "in_double",
  boolean: "in_bool",
  string: "in_str",
  char: "in_char",
  ListNode: "in_list",
  TreeNode: "in_tree",
  ListNodeCycle: "in_cycle",
  RandomList: "in_random",
  GraphNode: "in_graph",
};
const CPP_OUT: Record<string, string> = {
  int: "out_int",
  long: "out_int",
  uint32: "out_uint",
  double: "out_double",
  boolean: "out_bool",
  string: "out_str",
  char: "out_char",
  ListNode: "out_list",
  TreeNode: "out_tree",
  RandomList: "out_random",
  GraphNode: "out_graph",
};

export function cppIn(t: string, x: string): string {
  if (CPP_IN[t]) return `cfdrv::${CPP_IN[t]}(${x})`;
  const e = elementType(t)!;
  return `cfdrv::in_vec<${cppType(e)}>(${x}, [](const cfdrv::V& e) { return ${cppIn(e, "e")}; })`;
}
export function cppOut(t: string, x: string): string {
  if (CPP_OUT[t]) return `cfdrv::${CPP_OUT[t]}(${x})`;
  const e = elementType(t)!;
  // `T const&` (not `const T&`): for pointer element types the latter would mean pointer-to-const.
  const param = e === "boolean" ? "bool e" : `${cppType(e)} const& e`;
  return `cfdrv::out_vec(${x}, [](${param}) { return ${cppOut(e, "e")}; })`;
}

function cppPrelude(spec: ProblemSig) {
  const used = typesUsed(spec);
  const node = used.has("RandomList")
    ? "class Node { public: int val; Node* next; Node* random; Node(int _val) { val = _val; next = NULL; random = NULL; } };\n"
    : used.has("GraphNode")
      ? "class Node { public: int val; vector<Node*> neighbors; Node() { val = 0; neighbors = vector<Node*>(); } Node(int _val) { val = _val; neighbors = vector<Node*>(); } Node(int _val, vector<Node*> _neighbors) { val = _val; neighbors = _neighbors; } };\n"
      : "";
  return `#include <bits/stdc++.h>
using namespace std;
struct ListNode { int val; ListNode *next; ListNode() : val(0), next(nullptr) {} ListNode(int x) : val(x), next(nullptr) {} ListNode(int x, ListNode *next) : val(x), next(next) {} };
struct TreeNode { int val; TreeNode *left; TreeNode *right; TreeNode() : val(0), left(nullptr), right(nullptr) {} TreeNode(int x) : val(x), left(nullptr), right(nullptr) {} TreeNode(int x, TreeNode *left, TreeNode *right) : val(x), left(left), right(right) {} };
${node}`;
}

function cppRuntime(spec: ProblemSig) {
  const used = typesUsed(spec);
  const random = used.has("RandomList");
  const graph = used.has("GraphNode");
  return `namespace cfdrv {
struct V { int k = 0; std::string s; std::vector<V> a; };
static std::string S; static size_t P = 0;
static const size_t LIMIT = 200000;
static std::unordered_set<const void*> ORIG;
static void ws() { while (P < S.size() && isspace((unsigned char)S[P])) P++; }
static void utf8(std::string& o, unsigned cp) {
    if (cp < 0x80) o += (char)cp;
    else if (cp < 0x800) { o += (char)(0xC0 | (cp >> 6)); o += (char)(0x80 | (cp & 0x3F)); }
    else { o += (char)(0xE0 | (cp >> 12)); o += (char)(0x80 | ((cp >> 6) & 0x3F)); o += (char)(0x80 | (cp & 0x3F)); }
}
static V val() {
    ws();
    V v;
    char c = S[P];
    if (c == '[') {
        P++; v.k = 2; ws();
        if (S[P] == ']') { P++; return v; }
        while (true) { v.a.push_back(val()); ws(); char d = S[P++]; if (d == ']') return v; }
    }
    if (c == '"') {
        P++; v.k = 1;
        while (true) {
            char d = S[P++];
            if (d == '"') break;
            if (d == '\\\\') {
                char e = S[P++];
                switch (e) {
                    case 'n': v.s += '\\n'; break;
                    case 't': v.s += '\\t'; break;
                    case 'r': v.s += '\\r'; break;
                    case 'b': v.s += '\\b'; break;
                    case 'f': v.s += '\\f'; break;
                    case 'u': utf8(v.s, (unsigned)std::stoul(S.substr(P, 4), nullptr, 16)); P += 4; break;
                    default: v.s += e;
                }
            } else v.s += d;
        }
        return v;
    }
    size_t st = P;
    while (P < S.size() && S[P] != ',' && S[P] != ']' && !isspace((unsigned char)S[P])) P++;
    v.s = S.substr(st, P - st);
    return v;
}
static V parse(const std::string& s) { S = s; P = 0; return val(); }
inline int in_int(const V& v) { return std::stoi(v.s); }
inline long long in_long(const V& v) { return std::stoll(v.s); }
inline uint32_t in_uint(const V& v) { return (uint32_t)std::stoull(v.s); }
inline double in_double(const V& v) { return std::stod(v.s); }
inline bool in_bool(const V& v) { return v.s == "true"; }
inline std::string in_str(const V& v) { return v.s; }
inline char in_char(const V& v) { return v.s.empty() ? '\\0' : v.s[0]; }
template <class T, class Fn> std::vector<T> in_vec(const V& v, Fn f) { std::vector<T> r; r.reserve(v.a.size()); for (const V& x : v.a) r.push_back(f(x)); return r; }
inline ListNode* in_list(const V& v) { ListNode d(0); ListNode* c = &d; for (const V& x : v.a) { c->next = new ListNode(std::stoi(x.s)); c = c->next; } return d.next; }
inline ListNode* in_cycle(const V& v) {
    ListNode* h = in_list(v.a[0]); int pos = std::stoi(v.a[1].s);
    if (pos >= 0 && h) { ListNode* tail = h; ListNode* target = nullptr; int i = 0; while (true) { if (i == pos) target = tail; if (!tail->next) break; tail = tail->next; i++; } tail->next = target; }
    return h;
}
inline bool is_null(const V& v) { return v.k == 0 && v.s == "null"; }
inline TreeNode* in_tree(const V& v) {
    if (v.a.empty() || is_null(v.a[0])) return nullptr;
    TreeNode* root = new TreeNode(std::stoi(v.a[0].s)); std::deque<TreeNode*> q{root}; size_t i = 1;
    while (!q.empty() && i < v.a.size()) {
        TreeNode* n = q.front(); q.pop_front();
        if (i < v.a.size() && !is_null(v.a[i])) { n->left = new TreeNode(std::stoi(v.a[i].s)); q.push_back(n->left); } i++;
        if (i < v.a.size() && !is_null(v.a[i])) { n->right = new TreeNode(std::stoi(v.a[i].s)); q.push_back(n->right); } i++;
    }
    return root;
}
inline TreeNode* find_node(TreeNode* root, int val) { std::deque<TreeNode*> q; if (root) q.push_back(root); while (!q.empty()) { TreeNode* n = q.front(); q.pop_front(); if (n->val == val) return n; if (n->left) q.push_back(n->left); if (n->right) q.push_back(n->right); } return nullptr; }
${
  random
    ? `inline Node* in_random(const V& v) {
    std::vector<Node*> nodes; for (const V& p : v.a) nodes.push_back(new Node(std::stoi(p.a[0].s)));
    for (size_t i = 0; i < nodes.size(); i++) { if (i + 1 < nodes.size()) nodes[i]->next = nodes[i + 1]; if (!is_null(v.a[i].a[1])) nodes[i]->random = nodes[std::stoi(v.a[i].a[1].s)]; ORIG.insert(nodes[i]); }
    return nodes.empty() ? nullptr : nodes[0];
}
`
    : ""
}${
    graph
      ? `inline Node* in_graph(const V& v) {
    std::vector<Node*> nodes; for (size_t i = 0; i < v.a.size(); i++) nodes.push_back(new Node((int)i + 1));
    for (size_t i = 0; i < v.a.size(); i++) { for (const V& j : v.a[i].a) nodes[i]->neighbors.push_back(nodes[std::stoi(j.s) - 1]); ORIG.insert(nodes[i]); }
    return nodes.empty() ? nullptr : nodes[0];
}
`
      : ""
  }inline std::string q(const std::string& s) {
    std::string o = "\\"";
    for (unsigned char c : s) {
        switch (c) {
            case '"': o += "\\\\\\""; break;
            case '\\\\': o += "\\\\\\\\"; break;
            case '\\n': o += "\\\\n"; break;
            case '\\r': o += "\\\\r"; break;
            case '\\t': o += "\\\\t"; break;
            case '\\b': o += "\\\\b"; break;
            case '\\f': o += "\\\\f"; break;
            default:
                if (c < 0x20) { char b[8]; snprintf(b, sizeof b, "\\\\u%04x", c); o += b; }
                else o += (char)c;
        }
    }
    return o + "\\"";
}
inline std::string out_int(long long v) { return std::to_string(v); }
inline std::string out_uint(uint32_t v) { return std::to_string(v); }
inline std::string out_double(double v) { char b[64]; snprintf(b, sizeof b, "%.5f", v); return b; }
inline std::string out_bool(bool v) { return v ? "true" : "false"; }
inline std::string out_str(const std::string& v) { return q(v); }
inline std::string out_char(char v) { return q(std::string(1, v)); }
template <class T, class Fn> std::string out_vec(const std::vector<T>& v, Fn f) { std::string o = "["; for (size_t i = 0; i < v.size(); i++) { if (i) o += ","; o += f(v[i]); } return o + "]"; }
inline std::string out_list(ListNode* n) { std::string o = "["; size_t k = 0; while (n) { if (k++) o += ","; o += std::to_string(n->val); n = n->next; if (k > LIMIT) return q("OUTPUT_LIST_HAS_A_CYCLE"); } return o + "]"; }
inline std::string out_tree(TreeNode* root) {
    if (!root) return "[]";
    std::vector<std::string> out; std::deque<TreeNode*> qu{root};
    while (!qu.empty()) { TreeNode* n = qu.front(); qu.pop_front(); if (!n) { out.push_back("null"); continue; } out.push_back(std::to_string(n->val)); qu.push_back(n->left); qu.push_back(n->right); if (out.size() > 4 * LIMIT) return q("OUTPUT_TREE_TOO_LARGE"); }
    while (!out.empty() && out.back() == "null") out.pop_back();
    std::string o = "["; for (size_t i = 0; i < out.size(); i++) { if (i) o += ","; o += out[i]; } return o + "]";
}
${
  random
    ? `inline std::string out_random(Node* n) {
    std::vector<Node*> nodes; std::unordered_map<Node*, int> idx;
    while (n) { if (ORIG.count(n)) return q("NOT_A_DEEP_COPY"); idx[n] = (int)nodes.size(); nodes.push_back(n); n = n->next; if (nodes.size() > LIMIT) return q("OUTPUT_LIST_HAS_A_CYCLE"); }
    std::string o = "[";
    for (size_t i = 0; i < nodes.size(); i++) { Node* x = nodes[i]; if (x->random && !idx.count(x->random)) return q("RANDOM_POINTS_OUTSIDE_THE_COPY"); if (i) o += ","; o += "[" + std::to_string(x->val) + "," + (x->random ? std::to_string(idx[x->random]) : std::string("null")) + "]"; }
    return o + "]";
}
`
    : ""
}${
    graph
      ? `inline std::string out_graph(Node* s) {
    if (!s) return "[]";
    std::unordered_set<Node*> seen{s}; std::deque<Node*> qu{s}; std::map<int, Node*> byVal;
    while (!qu.empty()) { Node* n = qu.front(); qu.pop_front(); if (ORIG.count(n)) return q("NOT_A_DEEP_COPY"); byVal[n->val] = n; for (Node* m : n->neighbors) if (!seen.count(m)) { seen.insert(m); qu.push_back(m); } }
    std::string o = "["; bool first = true;
    for (auto& kv : byVal) { if (!first) o += ","; first = false; o += "["; for (size_t i = 0; i < kv.second->neighbors.size(); i++) { if (i) o += ","; o += std::to_string(kv.second->neighbors[i]->val); } o += "]"; }
    return o + "]";
}
`
      : ""
  }}  // namespace cfdrv
`;
}

function cppFunctionMain(sig: FunctionSig) {
  const lines: string[] = [];
  let treeVar: string | null = null;
  sig.params.forEach((p, i) => {
    if (p.type === "TreeNodeRef") {
      lines.push(`    TreeNode* a${i} = cfdrv::find_node(${treeVar ?? "nullptr"}, std::stoi(cfdrv::parse(cf_lines[${i}]).s));`);
    } else {
      lines.push(`    ${cppType(p.type)} a${i} = ${cppIn(p.type, `cfdrv::parse(cf_lines[${i}])`)};`);
      if (p.type === "TreeNode" && !treeVar) treeVar = `a${i}`;
    }
  });
  const call = `cf_sol.${sig.name}(${sig.params.map((_, i) => `a${i}`).join(", ")})`;
  lines.push("    Solution cf_sol;");
  if (sig.returnType === "void") {
    const k = sig.outputParam ?? 0;
    lines.push(`    ${call};`, `    std::string cf_res = ${cppOut(sig.params[k].type, `a${k}`)};`);
  } else {
    lines.push(`    auto cf_r = ${call};`, `    std::string cf_res = ${cppOut(sig.returnType, "cf_r")};`);
  }
  return lines.join("\n");
}

function cppArgs(params: Param[]) {
  return params.map((p, j) => `        ${cppType(p.type)} p${j} = ${cppIn(p.type, `a.a[${j}]`)};`).join("\n");
}

function cppClassMain(sig: ClassSig) {
  const branches = [
    `if (op == ${jq(sig.className)}) {
${cppArgs(sig.constructorParams)}
        cf_obj = new ${sig.className}(${sig.constructorParams.map((_, j) => `p${j}`).join(", ")}); cf_res += "null";
    }`,
    ...sig.methods.map((m) => {
      const call = `cf_obj->${m.name}(${m.params.map((_, j) => `p${j}`).join(", ")})`;
      return `if (op == ${jq(m.name)}) {
${cppArgs(m.params)}
        ${m.returnType === "void" ? `${call}; cf_res += "null";` : `auto cf_r = ${call}; cf_res += ${cppOut(m.returnType, "cf_r")};`}
    }`;
    }),
  ];
  return `    cfdrv::V cf_ops = cfdrv::parse(cf_lines[0]); cfdrv::V cf_args = cfdrv::parse(cf_lines[1]);
    ${sig.className}* cf_obj = nullptr; std::string cf_res = "[";
    for (size_t i = 0; i < cf_ops.a.size(); i++) {
    const std::string op = cf_ops.a[i].s; const cfdrv::V& a = cf_args.a[i];
    if (i) cf_res += ",";
    ${branches.join(" else ")}
    }
    cf_res += "]";`;
}

function cppRoundtripMain(sig: RoundtripSig) {
  return `    ${cppType(sig.valueType)} cf_v = ${cppIn(sig.valueType, "cfdrv::parse(cf_lines[0])")};
    ${sig.className} cf_c1, cf_c2;
    std::string cf_enc = cf_c1.${sig.encode}(cf_v);
    auto cf_dec = cf_c2.${sig.decode}(cf_enc);
    std::string cf_res = ${cppOut(sig.valueType, "cf_dec")};`;
}

function cppDriver(spec: ProblemSig) {
  const main = isClassSig(spec) ? cppClassMain(spec) : isRoundtripSig(spec) ? cppRoundtripMain(spec) : cppFunctionMain(spec as FunctionSig);
  return `// ---- CodeForge driver (do not edit) ----
${cppRuntime(spec)}
int main() {
    std::vector<std::string> cf_lines;
    std::string cf_line;
    while (std::getline(std::cin, cf_line)) {
        if (!cf_line.empty() && cf_line.back() == '\\r') cf_line.pop_back();
        if (cf_line.find_first_not_of(" \\t") != std::string::npos) cf_lines.push_back(cf_line);
    }
${main}
    std::cout << "\\n${RESULT_MARKER}\\n" << cf_res << "\\n";
    std::cout.flush();
    return 0;
}
`;
}
