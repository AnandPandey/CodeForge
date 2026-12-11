import { z } from "zod";
import {
  Checker,
  Difficulty,
  Language,
  ProblemMode,
  ProblemSource,
  SubmissionKind,
  SubmissionStatus,
  Visibility,
} from "@/app/generated/prisma/enums";
import { MAX_CODE_BYTES } from "@/constants/languages";
import { validateSig, type ProblemSig } from "@/lib/judge/spec";

const text = (max: number) => z.string().trim().min(1).max(max);
const optionalText = (max: number) =>
  z.string().trim().max(max).nullish().transform((v) => (v ? v : null));
const slug = z
  .string()
  .trim()
  .min(1)
  .max(100)
  .regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/, "Use lowercase letters, digits and hyphens");
const code = z
  .string()
  .refine((s) => Buffer.byteLength(s) <= MAX_CODE_BYTES, `Code exceeds ${MAX_CODE_BYTES} bytes`);

export const id = z.string().trim().min(1).max(64);
export const languageSchema = z.enum(Language);
export const languageCodeMap = z.partialRecord(languageSchema, code);

// ---------- Contests ----------

const contestFields = {
  title: text(200),
  slug: slug.optional(),
  university: optionalText(200),
  year: z.number().int().min(1950).max(2100).nullish(),
  round: optionalText(100),
  visibility: z.enum(Visibility).optional(),
  /** Required to make a contest public: the user confirms they may redistribute its content. */
  confirmRights: z.boolean().optional(),
  platform: optionalText(100),
  url: z.url().max(500).nullish(),
  description: optionalText(20_000),
  startTime: z.coerce.date().nullish(),
  endTime: z.coerce.date().nullish(),
};

const endAfterStart = (c: { startTime?: Date | null; endTime?: Date | null }) =>
  !c.startTime || !c.endTime || c.endTime >= c.startTime;

export const contestCreateSchema = z
  .object(contestFields)
  .refine(endAfterStart, { message: "endTime must be after startTime", path: ["endTime"] });

export const contestUpdateSchema = z
  .object(contestFields)
  .partial()
  .refine(endAfterStart, { message: "endTime must be after startTime", path: ["endTime"] });

// ---------- Problems ----------

/** A problem signature (function, design class or codec); see lib/judge/spec.ts. */
export const functionSpecSchema = z
  .custom<ProblemSig>((v) => typeof v === "object" && v !== null, "Invalid signature")
  .superRefine((v, ctx) => {
    const err = validateSig(v);
    if (err) ctx.addIssue({ code: "custom", message: err });
  });

const exampleSchema = z.object({
  input: z.string().max(10_000),
  output: z.string().max(10_000),
  explanation: z.string().max(5_000).optional(),
});

const problemFields = {
  contestId: id.nullish(),
  label: optionalText(10),
  order: z.number().int().min(0).max(10_000).optional(),
  title: text(200),
  slug: slug.optional(),
  difficulty: z.enum(Difficulty).optional(),
  mode: z.enum(ProblemMode).optional(),
  /** Roadmap topic slugs. */
  topics: z.array(slug).max(10).optional(),
  tags: z.array(z.string().trim().toLowerCase().min(1).max(40)).max(20).optional(),
  statement: text(100_000),
  hints: z.array(z.string().trim().min(1).max(2_000)).max(10).optional(),
  editorial: optionalText(50_000),
  externalUrl: z.url().max(500).nullish(),
  attribution: optionalText(500),
  checker: z.enum(Checker).optional(),
  specialJudge: optionalText(60),
  difficultyEstimated: z.boolean().optional(),
  visibility: z.enum(Visibility).optional(),
  isDraft: z.boolean().optional(),
  source: z.enum(ProblemSource).optional(),
  confirmRights: z.boolean().optional(),
  referenceLanguage: languageSchema.nullish(),
  referenceCode: z.string().max(MAX_CODE_BYTES).nullish(),
  originalHtml: z.string().max(2_000_000).nullish(),
  inputFormat: optionalText(20_000),
  outputFormat: optionalText(20_000),
  constraints: optionalText(20_000),
  examples: z.array(exampleSchema).max(20).optional(),
  functionSpec: functionSpecSchema.nullish(),
  starterTemplates: languageCodeMap.optional(),
  timeLimitMs: z.number().int().min(100).max(15_000).optional(),
  memoryLimitKb: z.number().int().min(16_384).max(524_288).optional(),
};

const functionModeNeedsSpec = (p: { mode?: string; functionSpec?: unknown }) =>
  p.mode !== ProblemMode.FUNCTION || p.functionSpec != null;

export const problemCreateSchema = z.object(problemFields).refine(functionModeNeedsSpec, {
  message: "FUNCTION mode problems require a functionSpec",
  path: ["functionSpec"],
});

export const problemUpdateSchema = z.object(problemFields).partial();

export const problemQuerySchema = z.object({
  contestId: id.optional(),
  difficulty: z.enum(Difficulty).optional(),
  topic: z.string().trim().max(50).optional(),
  tag: z.string().trim().max(50).optional(),
  list: z.string().trim().max(80).optional(),
  company: z.string().trim().max(80).optional(),
  judged: z.enum(["true", "false"]).transform((v) => v === "true").optional(),
  source: z.enum(["CURATED", "CUSTOM", "MINE"]).optional(),
  status: z.enum(["solved", "attempted", "unattempted"]).optional(),
  bookmarked: z.enum(["true", "false"]).transform((v) => v === "true").optional(),
  q: z.string().trim().max(100).optional(),
  sort: z.enum(["title", "difficulty", "newest", "default"]).optional(),
  page: z.coerce.number().int().min(1).max(10_000).optional(),
  pageSize: z.coerce.number().int().min(1).max(200).optional(),
});

// ---------- Test cases ----------

export const testCaseCreateSchema = z.object({
  input: z.string().max(1_000_000),
  expectedOutput: z.string().max(1_000_000),
  isSample: z.boolean().optional(),
  order: z.number().int().min(0).max(10_000).optional(),
});

export const testCaseBulkCreateSchema = z.object({
  testCases: z.array(testCaseCreateSchema).min(1).max(200),
  /** Replace all existing tests instead of appending. */
  replace: z.boolean().optional(),
});

export const testCaseReorderSchema = z.object({ order: z.array(id).max(500) });

// ---------- Notes, bookmarks, plans ----------

export const noteSchema = z.object({ content: z.string().max(50_000) });

export const testCaseUpdateSchema = testCaseCreateSchema.partial();

// ---------- Saved code ----------

export const savedCodeSchema = z.object({
  language: languageSchema,
  code,
});

// ---------- Submissions ----------

export const submissionCreateSchema = z.object({
  problemId: id,
  language: languageSchema,
  code: code.refine((s) => s.trim().length > 0, "Code is empty"),
  kind: z.enum(SubmissionKind).optional(),
  /** Run only: execute against this input instead of the sample tests. */
  customInput: z.string().max(1_000_000).nullish(),
});

export const submissionQuerySchema = z.object({
  problemId: id.optional(),
  status: z.enum(SubmissionStatus).optional(),
  kind: z.enum(SubmissionKind).optional(),
  limit: z.coerce.number().int().min(1).max(100).default(20),
  cursor: id.optional(),
});
