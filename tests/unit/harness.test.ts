import { describe, expect, it } from "vitest";
import { buildProgram, splitFunctionOutput, validateFunctionInput, RESULT_MARKER } from "@/lib/judge/harness";
import { functionStarter, type FunctionSpec } from "@/lib/templates";

const spec: FunctionSpec = {
  name: "pairSum",
  params: [
    { name: "nums", type: "int[]" },
    { name: "target", type: "int" },
  ],
  returnType: "int[]",
};

describe("harness", () => {
  it("leaves STDIN_STDOUT programs untouched", () => {
    expect(buildProgram("STDIN_STDOUT", null, "PYTHON", "print(1)")).toBe("print(1)");
  });
  it("appends a driver for FUNCTION problems in every language", () => {
    for (const lang of ["PYTHON", "JAVA", "CPP", "JAVASCRIPT"] as const) {
      const src = buildProgram("FUNCTION", spec, lang, functionStarter(spec, lang));
      expect(src).toContain("pairSum");
      expect(src).toContain(RESULT_MARKER);
    }
  });
  it("splits user prints from the returned value", () => {
    expect(splitFunctionOutput(`debug\n\n${RESULT_MARKER}\n[0,1]\n`)).toEqual({ userOutput: "debug\n", result: "[0,1]\n" });
    expect(splitFunctionOutput("crashed")).toEqual({ userOutput: "crashed", result: null });
  });
  it("validates FUNCTION test inputs", () => {
    expect(validateFunctionInput(spec, "[1,2,3]\n4\n")).toBeNull();
    expect(validateFunctionInput(spec, "[1,2,3]\n")).toMatch(/Expected 2/);
    expect(validateFunctionInput(spec, "[1,2,x]\n4")).toMatch(/not valid JSON/);
    expect(validateFunctionInput(spec, '["a"]\n4')).toMatch(/not a valid int\[\]/);
    expect(validateFunctionInput(spec, "[1]\n4.5")).toMatch(/not a valid int/);
  });
});
