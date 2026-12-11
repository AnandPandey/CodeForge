/**
 * Problem signatures understood by the judge drivers (lib/judge/harness.ts).
 *
 * Wire format: every argument is one line of JSON. Return values are printed
 * as JSON. Structured types use LeetCode's conventions:
 *   ListNode       [1,2,3]                 (empty list = [])
 *   ListNode[]     [[1,4],[2,5]]
 *   TreeNode       [3,9,20,null,null,15,7] (level order, trailing nulls trimmed)
 *   TreeNodeRef    5                       (value of a node in the first TreeNode argument)
 *   ListNodeCycle  [[3,2,0,-4],1]          (values, index the tail links to; -1 = no cycle)
 *   RandomList     [[7,null],[13,0]]       ([val, index of random node or null])
 *   GraphNode      [[2,4],[1,3],[2,4],[1,3]] (adjacency list of nodes 1..n; [] = no graph)
 *   char           "a"
 *   uint32         0..4294967295
 * Kinds:
 *   function   implement one method of class Solution
 *   class      design problems: line 1 = operation names, line 2 = argument lists
 *   roundtrip  Codec classes: the judge checks decode(encode(x)) == x
 */

export const SCALAR_TYPES = ["int", "long", "double", "boolean", "string", "char", "uint32"] as const;
export const STRUCT_TYPES = ["ListNode", "ListNode[]", "TreeNode", "TreeNodeRef", "ListNodeCycle", "RandomList", "GraphNode"] as const;
export const ARRAY_TYPES = [
  "int[]",
  "long[]",
  "double[]",
  "boolean[]",
  "string[]",
  "char[]",
  "int[][]",
  "string[][]",
  "char[][]",
] as const;
export const LIST_TYPES = [
  "list<int>",
  "list<long>",
  "list<double>",
  "list<boolean>",
  "list<string>",
  "list<list<int>>",
  "list<list<string>>",
] as const;

export const FUNCTION_TYPES = [...SCALAR_TYPES, ...ARRAY_TYPES, ...LIST_TYPES, ...STRUCT_TYPES] as const;
export type ValueType = (typeof FUNCTION_TYPES)[number];
export type ReturnType = ValueType | "void";

/** Types that may only appear as parameters (never returned). */
export const PARAM_ONLY: ValueType[] = ["TreeNodeRef", "ListNodeCycle"];

export type Param = { name: string; type: ValueType };

export type FunctionSig = {
  kind?: "function";
  name: string;
  params: Param[];
  returnType: ReturnType;
  /** For in-place problems (returnType "void"): index of the parameter whose final state is the answer. */
  outputParam?: number;
};

export type ClassSig = {
  kind: "class";
  className: string;
  constructorParams: Param[];
  methods: { name: string; params: Param[]; returnType: ReturnType }[];
};

export type RoundtripSig = {
  kind: "roundtrip";
  className: string;
  encode: string;
  decode: string;
  valueType: ValueType;
};

export type ProblemSig = FunctionSig | ClassSig | RoundtripSig;

export const isClassSig = (s: ProblemSig): s is ClassSig => s.kind === "class";
export const isRoundtripSig = (s: ProblemSig): s is RoundtripSig => s.kind === "roundtrip";
export const isFunctionSig = (s: ProblemSig): s is FunctionSig => !s.kind || s.kind === "function";

export const elementType = (t: string): string | null => {
  if (t.endsWith("[]")) return t.slice(0, -2);
  if (t.startsWith("list<")) return t.slice(5, -1);
  return null;
};

/** Every value type used anywhere in a signature (including nested element types). */
export function typesUsed(sig: ProblemSig): Set<string> {
  const out = new Set<string>();
  const add = (t: string) => {
    if (t === "void") return;
    out.add(t);
    const e = elementType(t);
    if (e) add(e);
    if (t === "TreeNodeRef") add("TreeNode");
    if (t === "ListNodeCycle") add("ListNode");
  };
  if (isClassSig(sig)) {
    sig.constructorParams.forEach((p) => add(p.type));
    sig.methods.forEach((m) => {
      m.params.forEach((p) => add(p.type));
      add(m.returnType);
    });
  } else if (isRoundtripSig(sig)) {
    add(sig.valueType);
    add("string");
  } else {
    sig.params.forEach((p) => add(p.type));
    add(sig.returnType);
  }
  return out;
}

export const usesRandomNode = (sig: ProblemSig) => typesUsed(sig).has("RandomList");
export const usesGraphNode = (sig: ProblemSig) => typesUsed(sig).has("GraphNode");

// ---------------------------------------------------------------------------
// Validation of wire-format inputs (used by editors, imports and the content pipeline)
// ---------------------------------------------------------------------------
const isInt = (v: unknown, min = -2147483648, max = 2147483647) => Number.isInteger(v) && (v as number) >= min && (v as number) <= max;

export function matchesType(value: unknown, t: string): boolean {
  switch (t) {
    case "int":
      return isInt(value);
    case "long":
      return Number.isInteger(value);
    case "uint32":
      return isInt(value, 0, 4294967295);
    case "double":
      return typeof value === "number" && Number.isFinite(value);
    case "boolean":
      return typeof value === "boolean";
    case "string":
      return typeof value === "string";
    case "char":
      return typeof value === "string" && value.length === 1;
    case "ListNode":
      return Array.isArray(value) && value.every((v) => isInt(v));
    case "ListNode[]":
      return Array.isArray(value) && value.every((v) => matchesType(v, "ListNode"));
    case "TreeNode":
      return Array.isArray(value) && value.every((v) => v === null || isInt(v)) && (value.length === 0 || value[0] !== null);
    case "TreeNodeRef":
      return isInt(value);
    case "ListNodeCycle":
      return (
        Array.isArray(value) &&
        value.length === 2 &&
        matchesType(value[0], "ListNode") &&
        isInt(value[1]) &&
        (value[1] as number) >= -1 &&
        (value[1] as number) < (value[0] as unknown[]).length
      );
    case "RandomList":
      return (
        Array.isArray(value) &&
        value.every(
          (p) =>
            Array.isArray(p) &&
            p.length === 2 &&
            isInt(p[0]) &&
            (p[1] === null || (isInt(p[1]) && (p[1] as number) >= 0 && (p[1] as number) < (value as unknown[]).length)),
        )
      );
    case "GraphNode":
      return (
        Array.isArray(value) &&
        value.every((adj) => Array.isArray(adj) && adj.every((v) => isInt(v) && v >= 1 && v <= (value as unknown[]).length))
      );
    default: {
      const e = elementType(t);
      return e !== null && Array.isArray(value) && value.every((v) => matchesType(v, e));
    }
  }
}

function parseLines(input: string) {
  return input.split("\n").filter((l) => l.trim() !== "");
}

function parseJson(line: string, what: string): { ok: true; value: unknown } | { ok: false; error: string } {
  try {
    return { ok: true, value: JSON.parse(line) };
  } catch {
    return { ok: false, error: `${what} is not valid JSON` };
  }
}

/** Returns an error message if `input` is not valid wire-format input for `sig`, else null. */
export function validateSigInput(sig: ProblemSig, input: string): string | null {
  const lines = parseLines(input);
  if (isClassSig(sig)) {
    if (lines.length !== 2) return "Expected 2 non-empty lines: the operation names and their argument lists";
    const ops = parseJson(lines[0], "Line 1");
    if (!ops.ok) return ops.error;
    const args = parseJson(lines[1], "Line 2");
    if (!args.ok) return args.error;
    if (!Array.isArray(ops.value) || !ops.value.every((o) => typeof o === "string")) return "Line 1 must be an array of operation names";
    if (!Array.isArray(args.value) || args.value.length !== ops.value.length) return "Line 2 must be an array with one argument list per operation";
    if (ops.value[0] !== sig.className) return `The first operation must be "${sig.className}"`;
    for (let i = 0; i < ops.value.length; i++) {
      const op = ops.value[i] as string;
      const a = args.value[i];
      const params = i === 0 ? sig.constructorParams : sig.methods.find((m) => m.name === op)?.params;
      if (!params) return `Unknown operation "${op}"`;
      if (i > 0 && op === sig.className) return `"${sig.className}" may only be the first operation`;
      if (!Array.isArray(a) || a.length !== params.length) return `Operation ${i + 1} (${op}) needs ${params.length} argument(s)`;
      for (let j = 0; j < params.length; j++) {
        if (!matchesType(a[j], params[j].type)) return `Operation ${i + 1} (${op}): argument ${params[j].name} is not a valid ${params[j].type}`;
      }
    }
    return null;
  }
  if (isRoundtripSig(sig)) {
    if (lines.length !== 1) return "Expected exactly 1 non-empty line";
    const v = parseJson(lines[0], "Line 1");
    if (!v.ok) return v.error;
    return matchesType(v.value, sig.valueType) ? null : `Line 1 is not a valid ${sig.valueType}`;
  }
  if (lines.length !== sig.params.length) {
    return `Expected ${sig.params.length} non-empty line(s) (one per parameter), found ${lines.length}`;
  }
  let tree: unknown = undefined;
  for (let i = 0; i < lines.length; i++) {
    const p = sig.params[i];
    const v = parseJson(lines[i], `Line ${i + 1} (${p.name})`);
    if (!v.ok) return v.error;
    if (!matchesType(v.value, p.type)) return `Line ${i + 1} (${p.name}) is not a valid ${p.type}`;
    if (p.type === "TreeNode" && tree === undefined) tree = v.value;
    if (p.type === "TreeNodeRef") {
      if (!Array.isArray(tree) || !tree.includes(v.value)) return `Line ${i + 1} (${p.name}) must be the value of a node in the tree`;
    }
  }
  return null;
}

/**
 * Words that are keywords in at least one supported language. A function, method,
 * class or parameter with one of these names would not compile in that language's
 * starter code (e.g. `register` in C++), so signatures may not use them.
 */
export const RESERVED_NAMES: ReadonlySet<string> = new Set(
  (
    // C++
    "alignas alignof and and_eq asm auto bitand bitor bool break case catch char class compl concept const consteval constexpr constinit const_cast continue co_await co_return co_yield decltype default delete do double dynamic_cast else enum explicit export extern false float for friend goto if inline int long mutable namespace new noexcept not not_eq nullptr operator or or_eq private protected public register reinterpret_cast requires return short signed sizeof static static_assert static_cast struct switch template this thread_local throw true try typedef typeid typename union unsigned using virtual void volatile wchar_t while xor xor_eq " +
    // Java
    "abstract assert boolean byte extends final finally implements import instanceof interface native null package strictfp super synchronized throws transient var " +
    // JavaScript
    "await debugger delete export function in let of typeof with yield arguments eval undefined " +
    // Python
    "as async def del elif except from global is lambda nonlocal pass raise None True False"
  ).split(" "),
);

export function validateSig(sig: ProblemSig): string | null {
  const plain = /^[A-Za-z_][A-Za-z0-9_]*$/;
  const ident = { test: (n: string) => plain.test(n) && !RESERVED_NAMES.has(n) };
  const checkParams = (ps: Param[]) => {
    for (const p of ps) {
      if (!ident.test(p.name)) return `Invalid parameter name "${p.name}"`;
      if (!(FUNCTION_TYPES as readonly string[]).includes(p.type)) return `Unsupported type "${p.type}"`;
    }
    return null;
  };
  const checkReturn = (t: string) =>
    t === "void" || ((FUNCTION_TYPES as readonly string[]).includes(t) && !PARAM_ONLY.includes(t as ValueType))
      ? null
      : `Unsupported return type "${t}"`;
  if (isClassSig(sig)) {
    if (!ident.test(sig.className)) return "Invalid class name";
    return (
      checkParams(sig.constructorParams) ??
      sig.methods.map((m) => (!ident.test(m.name) ? `Invalid method name "${m.name}"` : checkParams(m.params) ?? checkReturn(m.returnType))).find(Boolean) ??
      null
    );
  }
  if (isRoundtripSig(sig)) {
    if (![sig.className, sig.encode, sig.decode].every((n) => ident.test(n))) return "Invalid codec names";
    return (FUNCTION_TYPES as readonly string[]).includes(sig.valueType) && !PARAM_ONLY.includes(sig.valueType) ? null : "Unsupported value type";
  }
  if (!ident.test(sig.name)) return "Invalid method name";
  const e = checkParams(sig.params) ?? checkReturn(sig.returnType);
  if (e) return e;
  if (sig.params.some((p) => p.type === "TreeNodeRef") && !sig.params.some((p) => p.type === "TreeNode")) {
    return "TreeNodeRef parameters need a TreeNode parameter before them";
  }
  if (sig.returnType === "void") {
    if (sig.outputParam === undefined || sig.outputParam < 0 || sig.outputParam >= sig.params.length) {
      return "void functions need outputParam: the index of the parameter that holds the answer";
    }
  }
  return null;
}
