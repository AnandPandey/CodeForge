import { Language } from "@/app/generated/prisma/enums";

export const LANGUAGES = [
  { id: Language.PYTHON, label: "Python 3", monaco: "python", judge: "python" },
  { id: Language.JAVA, label: "Java 17", monaco: "java", judge: "java" },
  { id: Language.CPP, label: "C++17", monaco: "cpp", judge: "cpp" },
  { id: Language.JAVASCRIPT, label: "JavaScript", monaco: "javascript", judge: "javascript" },
] as const;

/**
 * Parameter/return types supported by FUNCTION-mode problems. Test inputs give
 * one argument per line in JSON notation (e.g. `[1,2,3]`, `"abc"`, `7`), and
 * return values are printed the same way (doubles with 5 decimals).
 */
export const FUNCTION_TYPES = [
  "int",
  "long",
  "double",
  "boolean",
  "string",
  "int[]",
  "long[]",
  "double[]",
  "boolean[]",
  "string[]",
  "int[][]",
] as const;

export const LANGUAGE_LABELS = Object.fromEntries(LANGUAGES.map((l) => [l.id, l.label])) as Record<Language, string>;

export type FunctionType = (typeof FUNCTION_TYPES)[number];

/** Max size of one submitted / saved source file. */
export const MAX_CODE_BYTES = 64 * 1024;
