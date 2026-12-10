import type { FunctionType } from "@/constants/languages";
import type { Language } from "@/app/generated/prisma/enums";

export type FunctionSpec = {
  name: string;
  params: { name: string; type: FunctionType }[];
  returnType: FunctionType;
};

export const JAVA_TYPES: Record<FunctionType, string> = {
  int: "int",
  long: "long",
  double: "double",
  boolean: "boolean",
  string: "String",
  "int[]": "int[]",
  "long[]": "long[]",
  "double[]": "double[]",
  "boolean[]": "boolean[]",
  "string[]": "String[]",
  "int[][]": "int[][]",
};

export const CPP_TYPES: Record<FunctionType, string> = {
  int: "int",
  long: "long long",
  double: "double",
  boolean: "bool",
  string: "string",
  "int[]": "vector<int>",
  "long[]": "vector<long long>",
  "double[]": "vector<double>",
  "boolean[]": "vector<bool>",
  "string[]": "vector<string>",
  "int[][]": "vector<vector<int>>",
};

const PY_TYPES: Record<FunctionType, string> = {
  int: "int",
  long: "int",
  double: "float",
  boolean: "bool",
  string: "str",
  "int[]": "List[int]",
  "long[]": "List[int]",
  "double[]": "List[float]",
  "boolean[]": "List[bool]",
  "string[]": "List[str]",
  "int[][]": "List[List[int]]",
};

const JS_TYPES: Record<FunctionType, string> = {
  int: "number",
  long: "number",
  double: "number",
  boolean: "boolean",
  string: "string",
  "int[]": "number[]",
  "long[]": "number[]",
  "double[]": "number[]",
  "boolean[]": "boolean[]",
  "string[]": "string[]",
  "int[][]": "number[][]",
};

const isArray = (t: FunctionType) => t.endsWith("[]");

/** LeetCode-style stub for a FUNCTION-mode problem: the user implements Solution.<name>. */
export function functionStarter(spec: FunctionSpec, language: Language): string {
  const { name, params, returnType } = spec;
  switch (language) {
    case "JAVA":
      return [
        "class Solution {",
        `    public ${JAVA_TYPES[returnType]} ${name}(${params.map((p) => `${JAVA_TYPES[p.type]} ${p.name}`).join(", ")}) {`,
        "        ",
        "    }",
        "}",
        "",
      ].join("\n");
    case "CPP": {
      const args = params.map((p) => {
        const t = CPP_TYPES[p.type];
        return isArray(p.type) || p.type === "string" ? `${t}& ${p.name}` : `${t} ${p.name}`;
      });
      return [
        "class Solution {",
        "public:",
        `    ${CPP_TYPES[returnType]} ${name}(${args.join(", ")}) {`,
        "        ",
        "    }",
        "};",
        "",
      ].join("\n");
    }
    case "PYTHON": {
      const usesList = [...params.map((p) => p.type), returnType].some(isArray);
      return [
        ...(usesList ? ["from typing import List", "", ""] : []),
        "class Solution:",
        `    def ${name}(self${params.map((p) => `, ${p.name}: ${PY_TYPES[p.type]}`).join("")}) -> ${PY_TYPES[returnType]}:`,
        "        pass",
        "",
      ].join("\n");
    }
    case "JAVASCRIPT":
      return [
        "class Solution {",
        "    /**",
        ...params.map((p) => `     * @param {${JS_TYPES[p.type]}} ${p.name}`),
        `     * @return {${JS_TYPES[returnType]}}`,
        "     */",
        `    ${name}(${params.map((p) => p.name).join(", ")}) {`,
        "        ",
        "    }",
        "}",
        "",
      ].join("\n");
  }
}

/** Minimal full-program templates for STDIN_STDOUT problems. */
export const STDIO_STARTERS: Record<Language, string> = {
  CPP: [
    "#include <bits/stdc++.h>",
    "using namespace std;",
    "",
    "int main() {",
    "    ios::sync_with_stdio(false);",
    "    cin.tie(nullptr);",
    "    ",
    "    return 0;",
    "}",
    "",
  ].join("\n"),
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
  JAVASCRIPT: [
    'const data = require("fs").readFileSync(0, "utf8").split(/\s+/).filter(Boolean);',
    "let pos = 0;",
    "const next = () => data[pos++];",
    "",
    "",
  ].join("\n"),
};

export function starterFor(
  problem: { mode: string; functionSpec: unknown; starterTemplates: unknown },
  lang: Language,
): string {
  const authored = (problem.starterTemplates as Partial<Record<Language, string>> | null)?.[lang];
  if (authored?.trim()) return authored;
  const spec = problem.functionSpec as FunctionSpec | null;
  return problem.mode === "FUNCTION" && spec ? functionStarter(spec, lang) : STDIO_STARTERS[lang];
}
