import { describe, expect, it } from "vitest";
import { matchesType, validateSig, validateSigInput, type ProblemSig } from "@/lib/judge/spec";
import { functionStarter } from "@/lib/templates";
import { buildProgram, remapErrorLines } from "@/lib/judge/harness";

const fn = (params: [string, string][], returnType: string, extra: object = {}): ProblemSig =>
  ({ name: "f", params: params.map(([name, type]) => ({ name, type })), returnType, ...extra }) as ProblemSig;

describe("matchesType", () => {
  it.each([
    ["int", 5, true],
    ["int", 2147483648, false],
    ["int", 1.5, false],
    ["uint32", 4294967295, true],
    ["uint32", -1, false],
    ["char", "a", true],
    ["char", "ab", false],
    ["double", 1.5, true],
    ["int[]", [1, 2], true],
    ["int[]", [1, "2"], false],
    ["list<list<string>>", [["a"], []], true],
    ["ListNode", [1, 2, 3], true],
    ["ListNode", [1, null], false],
    ["TreeNode", [1, null, 2], true],
    ["TreeNode", [null, 1], false],
    ["ListNodeCycle", [[1, 2], 1], true],
    ["ListNodeCycle", [[1, 2], 2], false],
    ["RandomList", [[1, null], [2, 0]], true],
    ["RandomList", [[1, 5]], false],
    ["GraphNode", [[2], [1]], true],
    ["GraphNode", [[3]], false],
  ])("%s %j -> %s", (type, value, ok) => expect(matchesType(value, type)).toBe(ok));
});

describe("validateSigInput", () => {
  it("function inputs: one JSON argument per line", () => {
    const sig = fn([["nums", "int[]"], ["target", "int"]], "int[]");
    expect(validateSigInput(sig, "[1,2]\n3\n")).toBeNull();
    expect(validateSigInput(sig, "[1,2]\n")).toMatch(/Expected 2/);
    expect(validateSigInput(sig, "[1,x]\n3")).toMatch(/not valid JSON/);
    expect(validateSigInput(sig, '["a"]\n3')).toMatch(/not a valid int\[\]/);
  });
  it("tree node references must name a value in the tree", () => {
    const sig = fn([["root", "TreeNode"], ["p", "TreeNodeRef"]], "TreeNode");
    expect(validateSigInput(sig, "[2,1,3]\n3")).toBeNull();
    expect(validateSigInput(sig, "[2,1,3]\n9")).toMatch(/node in the tree/);
  });
  it("design classes validate operations and arguments", () => {
    const sig: ProblemSig = {
      kind: "class",
      className: "Stack",
      constructorParams: [],
      methods: [{ name: "push", params: [{ name: "v", type: "int" }], returnType: "void" }, { name: "top", params: [], returnType: "int" }],
    };
    expect(validateSigInput(sig, '["Stack","push","top"]\n[[],[1],[]]\n')).toBeNull();
    expect(validateSigInput(sig, '["push"]\n[[1]]\n')).toMatch(/first operation/);
    expect(validateSigInput(sig, '["Stack","pop"]\n[[],[]]\n')).toMatch(/Unknown operation/);
    expect(validateSigInput(sig, '["Stack","push"]\n[[],["x"]]\n')).toMatch(/not a valid int/);
    expect(validateSigInput(sig, '["Stack","top"]\n[[],[1]]\n')).toMatch(/needs 0 argument/);
  });
  it("codecs take a single value", () => {
    const sig: ProblemSig = { kind: "roundtrip", className: "Codec", encode: "serialize", decode: "deserialize", valueType: "TreeNode" };
    expect(validateSigInput(sig, "[1,2,3]\n")).toBeNull();
    expect(validateSigInput(sig, "[1,2,3]\n[4]\n")).toMatch(/exactly 1/);
  });
});

describe("validateSig", () => {
  it("rejects bad signatures", () => {
    expect(validateSig(fn([["x", "int"]], "int"))).toBeNull();
    expect(validateSig(fn([["1x", "int"]], "int"))).toMatch(/Invalid parameter name/);
    expect(validateSig(fn([["x", "map"]], "int"))).toMatch(/Unsupported type/);
    expect(validateSig(fn([["p", "TreeNodeRef"]], "int"))).toMatch(/TreeNode parameter/);
    expect(validateSig(fn([["x", "int[]"]], "void"))).toMatch(/outputParam/);
    expect(validateSig(fn([["x", "int[]"]], "void", { outputParam: 0 }))).toBeNull();
    expect(validateSig(fn([["x", "int"]], "TreeNodeRef"))).toMatch(/return type/);
  });
});

describe("starter code and program building", () => {
  it("generates LeetCode-style starters with node definitions in every language", () => {
    const sig = fn([["head", "ListNode"]], "ListNode");
    expect(functionStarter(sig, "PYTHON")).toContain("class ListNode");
    expect(functionStarter(sig, "PYTHON")).toContain("def f(self, head: Optional[ListNode]) -> Optional[ListNode]:");
    expect(functionStarter(sig, "JAVA")).toContain("public ListNode f(ListNode head)");
    expect(functionStarter(sig, "CPP")).toContain("ListNode* f(ListNode* head)");
    expect(functionStarter(sig, "JAVASCRIPT")).toContain("@param {ListNode} head");
  });
  it("generates design-class starters", () => {
    const sig: ProblemSig = { kind: "class", className: "MinStack", constructorParams: [], methods: [{ name: "getMin", params: [], returnType: "int" }] };
    expect(functionStarter(sig, "PYTHON")).toMatch(/class MinStack:[\s\S]*def __init__\(self\)[\s\S]*def getMin\(self\) -> int:/);
    expect(functionStarter(sig, "JAVA")).toContain("public MinStack()");
    expect(functionStarter(sig, "CPP")).toContain("MinStack()");
  });
  it("leaves STDIN problems untouched and shifts Python error lines back to the user's code", () => {
    expect(buildProgram("STDIN_STDOUT", null, "PYTHON", "print(1)")).toBe("print(1)");
    expect(remapErrorLines("PYTHON", 'File "main.py", line 4, in f')).toBe('File "main.py", line 3, in f');
    expect(remapErrorLines("JAVA", "Main.java:4: error")).toBe("Main.java:4: error");
  });
});

describe("validateSig reserved names", () => {
  const cls = (method: string, param = "tag") => ({
    kind: "class" as const,
    className: "Registry",
    constructorParams: [],
    methods: [{ name: method, params: [{ name: param, type: "string" as const }], returnType: "boolean" as const }],
  });
  it("rejects names that are keywords in a supported language", () => {
    for (const bad of ["register", "delete", "new", "class", "default", "lambda", "final"]) {
      expect(validateSig(cls(bad)), bad).toMatch(/Invalid method name/);
      expect(validateSig(cls("ok", bad)), bad).toMatch(/Invalid parameter name/);
    }
  });
  it("accepts ordinary names", () => {
    expect(validateSig(cls("addTag"))).toBeNull();
    expect(validateSig(cls("unregister"))).toBeNull();
  });
});
