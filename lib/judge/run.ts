import "server-only";
import { prisma } from "@/lib/prisma";
import { ApiError } from "@/lib/api";
import { LANGUAGES } from "@/constants/languages";
import type { ProblemSig } from "./spec";
import type { TestResult } from "@/lib/judge-types";
import type { Language, SubmissionKind, SubmissionStatus } from "@/app/generated/prisma/enums";
import { buildProgram, remapErrorLines, splitFunctionOutput } from "./harness";
import { answersMatch, outputsMatch, type CheckerKind } from "./compare";
import { executeOnJudge, JudgeUnavailableError, type JudgeLanguage, type JudgeRunStatus } from "./client";

const judgeLanguage = (l: Language) => LANGUAGES.find((x) => x.id === l)!.judge as JudgeLanguage;

type JudgeTest = { input: string; expected: string | null; visible: boolean; isSample: boolean };

type ProblemForJudge = {
  id: string;
  mode: "FUNCTION" | "STDIN_STDOUT";
  functionSpec: unknown;
  checker: CheckerKind;
  specialJudge?: string | null;
  timeLimitMs: number;
  memoryLimitKb: number;
};

export type ExecutedTest = {
  status: SubmissionStatus;
  actual: string | null;
  userOutput: string;
  stderr: string;
  timeMs: number;
  memoryKb: number | null;
};

const RUN_STATUS: Record<Exclude<JudgeRunStatus, "OK">, SubmissionStatus> = {
  TIME_LIMIT_EXCEEDED: "TIME_LIMIT_EXCEEDED",
  MEMORY_LIMIT_EXCEEDED: "MEMORY_LIMIT_EXCEEDED",
  OUTPUT_LIMIT_EXCEEDED: "OUTPUT_LIMIT_EXCEEDED",
  RUNTIME_ERROR: "RUNTIME_ERROR",
};

/**
 * Compiles and runs `code` against `tests` on the judge and grades each test.
 * Shared by user submissions and reference-solution validation.
 */
export async function executeTests(
  problem: ProblemForJudge,
  language: Language,
  code: string,
  tests: { input: string; expected: string | null }[],
): Promise<{ compileError: string | null; tests: ExecutedTest[] }> {
  const spec = problem.mode === "FUNCTION" ? (problem.functionSpec as ProblemSig | null) : null;
  const response = await executeOnJudge({
    language: judgeLanguage(language),
    source: buildProgram(problem.mode, spec, language, code),
    tests: tests.map((t, i) => ({ id: i, input: t.input })),
    timeLimitMs: problem.timeLimitMs,
    memoryLimitMb: Math.round(problem.memoryLimitKb / 1024),
  });
  if (!response.compile.ok) return { compileError: remapErrorLines(language, response.compile.output || "Compilation failed"), tests: [] };

  const graded = response.results.map((r, i): ExecutedTest => {
    let actual: string | null = r.stdout;
    let userOutput = "";
    if (spec) {
      const split = splitFunctionOutput(r.stdout);
      actual = split.result;
      userOutput = split.userOutput;
    }
    let status: SubmissionStatus;
    if (r.status !== "OK") status = RUN_STATUS[r.status];
    else if (actual === null) status = "RUNTIME_ERROR";
    else if (tests[i].expected === null) status = "ACCEPTED";
    else {
      const ok = spec
        ? answersMatch(actual, tests[i].expected!, problem.checker, { input: tests[i].input, specialJudge: problem.specialJudge })
        : outputsMatch(actual, tests[i].expected!, problem.checker);
      status = ok ? "ACCEPTED" : "WRONG_ANSWER";
    }
    return { status, actual, userOutput, stderr: remapErrorLines(language, r.stderr), timeMs: r.timeMs, memoryKb: r.memoryKb };
  });
  return { compileError: null, tests: graded };
}

/**
 * Judges a Run or Submit for a user and persists the Submission (and progress
 * for Submit). Hidden test inputs, expected outputs, program output and stderr
 * for hidden tests are never included in the stored/returned results.
 */
export async function judgeSubmission(opts: {
  userId: string;
  problemId: string;
  language: Language;
  code: string;
  kind: SubmissionKind;
  customInput?: string | null;
}) {
  const { userId, language, code, kind } = opts;
  const problem = await prisma.problem.findUniqueOrThrow({
    where: { id: opts.problemId },
    include: { testCases: { orderBy: [{ isSample: "desc" }, { order: "asc" }, { createdAt: "asc" }] } },
  });
  const hiddenCount = problem.testCases.filter((t) => !t.isSample).length;

  let tests: JudgeTest[];
  if (kind === "RUN" && opts.customInput != null) {
    let expected: string | null = null;
    if (problem.referenceCode && problem.referenceLanguage) {
      // Use the trusted reference (run in the same sandbox) to produce the expected output.
      const ref = await executeTests(problem, problem.referenceLanguage, problem.referenceCode, [
        { input: opts.customInput, expected: null },
      ]).catch(() => null);
      const t = ref?.tests[0];
      if (t && t.status === "ACCEPTED" && t.actual !== null) expected = t.actual;
    }
    tests = [{ input: opts.customInput, expected, visible: true, isSample: true }];
  } else if (kind === "RUN") {
    tests = problem.testCases
      .filter((t) => t.isSample)
      .map((t) => ({ input: t.input, expected: t.expectedOutput, visible: true, isSample: true }));
    if (tests.length === 0) throw new ApiError(400, "no_tests", "This problem has no sample tests. Use custom input or Submit.");
  } else {
    tests = problem.testCases.map((t) => ({
      input: t.input,
      expected: t.expectedOutput,
      visible: t.isSample,
      isSample: t.isSample,
    }));
    if (tests.length === 0) throw new ApiError(400, "no_tests", "This problem has no test cases configured yet.");
  }

  const submission = await prisma.submission.create({
    data: { userId, problemId: problem.id, kind, language, code, status: "RUNNING", totalCount: tests.length },
    select: { id: true },
  });

  let status: SubmissionStatus;
  let compileOutput: string | null = null;
  let errorMessage: string | null = null;
  let results: TestResult[] = [];
  let passed = 0;
  let timeMs: number | null = null;
  let memoryKb: number | null = null;

  try {
    const run = await executeTests(problem, language, code, tests);
    if (run.compileError !== null) {
      status = "COMPILATION_ERROR";
      compileOutput = run.compileError.slice(0, 8000);
    } else {
      results = run.tests.map((t, i): TestResult => {
        const base = { index: i, isSample: tests[i].isSample, status: t.status, timeMs: t.timeMs, memoryKb: t.memoryKb };
        if (!tests[i].visible) return base;
        return {
          ...base,
          input: tests[i].input,
          expectedOutput: tests[i].expected ?? undefined,
          actualOutput: t.actual ?? "",
          stdout: t.userOutput || undefined,
          stderr: t.stderr || undefined,
        };
      });
      passed = run.tests.filter((t) => t.status === "ACCEPTED").length;
      timeMs = Math.max(0, ...run.tests.map((t) => t.timeMs));
      const mems = run.tests.map((t) => t.memoryKb ?? 0);
      memoryKb = mems.length ? Math.max(...mems) : null;
      const firstFail = run.tests.findIndex((t) => t.status !== "ACCEPTED");
      if (firstFail < 0) {
        status = kind === "SUBMIT" && hiddenCount === 0 ? "PASSED_SAMPLES" : "ACCEPTED";
      } else {
        status = run.tests[firstFail].status;
        errorMessage = tests[firstFail].visible
          ? `Failed on ${tests[firstFail].isSample ? "sample" : "custom"} test ${firstFail + 1}`
          : `Failed on hidden test ${firstFail + 1} of ${tests.length}`;
      }
    }
  } catch (err) {
    if (!(err instanceof JudgeUnavailableError)) console.error("[judge] unexpected error", err);
    status = "INTERNAL_ERROR";
    errorMessage =
      err instanceof JudgeUnavailableError ? err.message : "The judge failed unexpectedly. Your code was not graded.";
  }

  const now = new Date();
  await prisma.submission.update({
    where: { id: submission.id },
    data: {
      status,
      passedCount: passed,
      timeMs,
      memoryKb,
      compileOutput,
      errorMessage,
      results: results as object[],
      completedAt: now,
    },
  });

  if (kind === "SUBMIT" && status !== "INTERNAL_ERROR") {
    const solvedNow = status === "ACCEPTED";
    await prisma.userProblemState.upsert({
      where: { userId_problemId: { userId, problemId: problem.id } },
      create: {
        userId,
        problemId: problem.id,
        attempts: 1,
        lastStatus: status,
        lastSubmittedAt: now,
        solved: solvedNow,
        solvedAt: solvedNow ? now : null,
      },
      update: {
        attempts: { increment: 1 },
        lastStatus: status,
        lastSubmittedAt: now,
        // Once solved, a later wrong submission does not un-solve the problem.
        ...(solvedNow ? { solved: true } : {}),
      },
    });
    if (solvedNow) {
      await prisma.userProblemState.updateMany({
        where: { userId, problemId: problem.id, solvedAt: null },
        data: { solvedAt: now },
      });
    }
  }

  return submission.id;
}

/**
 * Runs the problem's trusted reference solution on every test case. Returns,
 * per test, whether the stored expected output matches what the reference
 * produced, and the reference output. Owner/admin only (callers check).
 */
export async function validateWithReference(problemId: string) {
  const problem = await prisma.problem.findUniqueOrThrow({
    where: { id: problemId },
    include: { testCases: { orderBy: [{ isSample: "desc" }, { order: "asc" }, { createdAt: "asc" }] } },
  });
  if (!problem.referenceCode || !problem.referenceLanguage) {
    throw new ApiError(400, "no_reference", "Add a reference solution first");
  }
  if (problem.testCases.length === 0) throw new ApiError(400, "no_tests", "There are no test cases to validate");
  const run = await executeTests(
    problem,
    problem.referenceLanguage,
    problem.referenceCode,
    problem.testCases.map((t) => ({ input: t.input, expected: t.expectedOutput })),
  ).catch((err) => {
    if (err instanceof JudgeUnavailableError) throw new ApiError(503, "judge_unavailable", err.message);
    throw err;
  });
  if (run.compileError !== null) return { compileError: run.compileError, tests: [] };
  return {
    compileError: null,
    tests: run.tests.map((t, i) => ({
      testCaseId: problem.testCases[i].id,
      isSample: problem.testCases[i].isSample,
      status: t.status,
      matches: t.status === "ACCEPTED",
      referenceOutput: t.actual,
      stderr: t.stderr.slice(0, 2000),
      timeMs: t.timeMs,
    })),
  };
}
