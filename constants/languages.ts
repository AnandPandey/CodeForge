import { Language } from "@/app/generated/prisma/enums";
export { FUNCTION_TYPES, type ValueType as FunctionType } from "@/lib/judge/spec";

export const LANGUAGES = [
  { id: Language.PYTHON, label: "Python 3", monaco: "python", judge: "python", ext: "py" },
  { id: Language.JAVA, label: "Java 17", monaco: "java", judge: "java", ext: "java" },
  { id: Language.CPP, label: "C++17", monaco: "cpp", judge: "cpp", ext: "cpp" },
  { id: Language.JAVASCRIPT, label: "JavaScript", monaco: "javascript", judge: "javascript", ext: "js" },
] as const;

export const LANGUAGE_LABELS = Object.fromEntries(LANGUAGES.map((l) => [l.id, l.label])) as Record<Language, string>;

/** Max size of one submitted / saved source file. */
export const MAX_CODE_BYTES = 64 * 1024;
