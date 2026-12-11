import { prisma } from "@/lib/prisma";
import { byIdOrSlug, canEditProblem, visibleProblemWhere, type Viewer } from "@/lib/access";
import type { Prisma } from "@/app/generated/prisma/client";
import type { Difficulty, ProblemSource } from "@/app/generated/prisma/enums";

export { byIdOrSlug };

/** userId that can never match a real row; used to filter per-user relations for guests. */
const NOBODY = "__guest__";
const uid = (viewer: Viewer) => viewer?.id ?? NOBODY;

const topicSelect = { topic: { select: { slug: true, name: true } } } as const;

/** Fields safe to send to anyone who can see the problem. Never includes hidden test content. */
export const problemDetailInclude = (viewer: Viewer) =>
  ({
    contest: { select: { id: true, title: true, slug: true } },
    topics: { select: topicSelect },
    companies: { select: { company: { select: { slug: true, name: true } } } },
    collections: { select: { collection: { select: { slug: true, name: true } } }, where: { collection: { visibility: "PUBLIC" } } },
    testCases: {
      where: { isSample: true },
      orderBy: [{ order: "asc" }, { createdAt: "asc" }],
      select: { id: true, input: true, expectedOutput: true, order: true },
    },
    states: {
      where: { userId: uid(viewer) },
      select: { solved: true, selfReported: true, solvedAt: true, attempts: true, lastStatus: true, lastSubmittedAt: true },
    },
    bookmarks: { where: { userId: uid(viewer) }, select: { createdAt: true } },
    _count: { select: { testCases: { where: { isSample: false } } } },
  }) satisfies Prisma.ProblemInclude;

type ProblemDetailRow = Prisma.ProblemGetPayload<{ include: ReturnType<typeof problemDetailInclude> }>;

export function serializeProblemDetail(p: ProblemDetailRow, viewer: Viewer) {
  // Strip private fields: reference solution and the raw uploaded HTML.
  const { testCases, states, bookmarks, _count, topics, companies, collections, referenceCode, referenceLanguage, originalHtml, ...rest } = p;
  void referenceCode;
  void originalHtml;
  return {
    ...rest,
    topics: topics.map((t) => t.topic),
    companies: companies.map((c) => c.company),
    lists: collections.map((c) => c.collection),
    hasTests: testCases.length > 0 || _count.testCases > 0,
    sampleTestCases: testCases,
    hiddenTestCount: _count.testCases,
    hasReference: Boolean(referenceLanguage),
    state: states[0] ?? null,
    bookmarked: bookmarks.length > 0,
    canEdit: canEditProblem(viewer, p),
  };
}

export type ProblemDetail = ReturnType<typeof serializeProblemDetail>;

export const problemSummarySelect = (viewer: Viewer) =>
  ({
    id: true,
    slug: true,
    title: true,
    label: true,
    order: true,
    difficulty: true,
    mode: true,
    source: true,
    visibility: true,
    isDraft: true,
    tags: true,
    ownerId: true,
    contestId: true,
    createdAt: true,
    difficultyEstimated: true,
    externalUrl: true,
    testCases: { take: 1, select: { id: true } },
    topics: { select: topicSelect },
    contest: { select: { id: true, title: true, slug: true } },
    states: {
      where: { userId: uid(viewer) },
      select: { solved: true, attempts: true, lastStatus: true, lastSubmittedAt: true },
    },
    bookmarks: { where: { userId: uid(viewer) }, select: { createdAt: true } },
    _count: { select: { testCases: { where: { isSample: false } } } },
  }) satisfies Prisma.ProblemSelect;

type ProblemSummaryRow = Prisma.ProblemGetPayload<{ select: ReturnType<typeof problemSummarySelect> }>;

export function serializeProblemSummary({ states, bookmarks, topics, _count, testCases, ...rest }: ProblemSummaryRow) {
  return {
    ...rest,
    /** False for catalog entries CodeForge cannot run (link-out problems). */
    judged: testCases.length > 0,
    topics: topics.map((t) => t.topic),
    hiddenTestCount: _count.testCases,
    state: states[0] ?? null,
    bookmarked: bookmarks.length > 0,
  };
}

export type ProblemSummary = ReturnType<typeof serializeProblemSummary>;

export type ProblemFilters = {
  contestId?: string;
  difficulty?: Difficulty;
  topic?: string;
  tag?: string;
  list?: string;
  company?: string;
  judged?: boolean;
  source?: ProblemSource | "MINE";
  status?: "solved" | "attempted" | "unattempted";
  bookmarked?: boolean;
  q?: string;
  sort?: "title" | "difficulty" | "newest" | "default";
  page?: number;
  pageSize?: number;
};

const DIFFICULTY_RANK: Record<Difficulty, number> = { EASY: 0, MEDIUM: 1, HARD: 2 };

export function problemFilterWhere(viewer: Viewer, f: ProblemFilters): Prisma.ProblemWhereInput {
  const me = { userId: uid(viewer) };
  const and: Prisma.ProblemWhereInput[] = [visibleProblemWhere(viewer)];
  if (f.contestId) and.push({ contestId: f.contestId });
  if (f.difficulty) and.push({ difficulty: f.difficulty });
  if (f.topic) and.push({ topics: { some: { topic: { slug: f.topic } } } });
  if (f.tag) and.push({ tags: { has: f.tag } });
  if (f.list) and.push({ collections: { some: { collection: { slug: f.list, OR: [{ visibility: "PUBLIC" }, { ownerId: uid(viewer) }] } } } });
  if (f.company) and.push({ companies: { some: { company: { slug: f.company } } } });
  if (f.judged === true) and.push({ testCases: { some: {} } });
  if (f.judged === false) and.push({ testCases: { none: {} } });
  if (f.source === "MINE") and.push({ ownerId: uid(viewer) });
  else if (f.source) and.push({ source: f.source });
  if (f.bookmarked) and.push({ bookmarks: { some: me } });
  if (f.status === "solved") and.push({ states: { some: { ...me, solved: true } } });
  if (f.status === "attempted") and.push({ states: { some: { ...me, solved: false, attempts: { gt: 0 } } } });
  if (f.status === "unattempted") and.push({ states: { none: { ...me, attempts: { gt: 0 } } } });
  if (f.q) {
    const q = f.q.trim();
    and.push({
      OR: [
        { title: { contains: q, mode: "insensitive" } },
        { tags: { has: q.toLowerCase() } },
        { topics: { some: { topic: { name: { contains: q, mode: "insensitive" } } } } },
      ],
    });
  }
  return { AND: and };
}

/** Problem summaries matching the filters, paginated. Shared by the API and pages. */
/** Number of problems matching the filters, without loading any rows (for headers and totals). */
export function countProblems(viewer: Viewer, f: ProblemFilters = {}) {
  return prisma.problem.count({ where: problemFilterWhere(viewer, f) });
}

export async function listProblems(viewer: Viewer, f: ProblemFilters) {
  const where = problemFilterWhere(viewer, f);
  const pageSize = Math.min(Math.max(f.pageSize ?? 50, 1), 200);
  const page = Math.max(f.page ?? 1, 1);
  const orderBy: Prisma.ProblemOrderByWithRelationInput[] =
    f.sort === "title"
      ? [{ title: "asc" }]
      : f.sort === "newest"
        ? [{ createdAt: "desc" }]
        : f.sort === "difficulty"
          ? [{ difficulty: "asc" }, { title: "asc" }]
          : [{ source: "asc" }, { order: "asc" }, { createdAt: "asc" }];
  const [total, rows] = await Promise.all([
    prisma.problem.count({ where }),
    prisma.problem.findMany({
      where,
      orderBy,
      skip: (page - 1) * pageSize,
      take: pageSize,
      select: problemSummarySelect(viewer),
    }),
  ]);
  let problems = rows.map(serializeProblemSummary);
  // Postgres sorts enums by declaration order (EASY < MEDIUM < HARD) already; keep stable for clarity.
  if (f.sort === "difficulty") problems = problems.sort((a, b) => DIFFICULTY_RANK[a.difficulty] - DIFFICULTY_RANK[b.difficulty]);
  return { problems, total, page, pageSize, pageCount: Math.max(1, Math.ceil(total / pageSize)) };
}

/** Public problem view (sample tests only) plus the user's saved code and note, for the workspace. */
export async function getWorkspaceData(viewer: Viewer, key: string) {
  const problem = await prisma.problem.findFirst({
    where: { AND: [byIdOrSlug(key), visibleProblemWhere(viewer)] },
    include: problemDetailInclude(viewer),
  });
  if (!problem) return null;
  const [state, note, related] = await Promise.all([
    viewer
      ? prisma.userProblemState.findUnique({
          where: { userId_problemId: { userId: viewer.id, problemId: problem.id } },
          select: { savedCode: true },
        })
      : null,
    viewer
      ? prisma.problemNote.findUnique({
          where: { userId_problemId: { userId: viewer.id, problemId: problem.id } },
          select: { content: true, updatedAt: true },
        })
      : null,
    problem.topics.length
      ? prisma.problem.findMany({
          where: {
            AND: [
              visibleProblemWhere(viewer),
              { id: { not: problem.id } },
              { topics: { some: { topic: { slug: { in: problem.topics.map((t) => t.topic.slug) } } } } },
            ],
          },
          select: { slug: true, title: true, difficulty: true },
          take: 5,
          orderBy: { order: "asc" },
        })
      : [],
  ]);
  return {
    problem: serializeProblemDetail(problem, viewer),
    savedCode: (state?.savedCode ?? {}) as Partial<Record<string, string>>,
    note: note?.content ?? "",
    related,
  };
}

/** Everything the problem editor needs. Callers must have checked edit permission. */
export async function getProblemForEdit(key: string) {
  const problem = await prisma.problem.findFirst({
    where: byIdOrSlug(key),
    include: {
      contest: { select: { id: true, title: true, slug: true } },
      topics: { select: topicSelect },
      testCases: { orderBy: [{ isSample: "desc" }, { order: "asc" }, { createdAt: "asc" }] },
    },
  });
  if (!problem) return null;
  const { testCases, topics, ...rest } = problem;
  return { ...rest, topics: topics.map((t) => t.topic.slug), testCases: testCases.map(serializeTestCaseForOwner) };
}

const MAX_INLINE_TEST_BYTES = 64 * 1024;

/**
 * Test cases as shown to the problem's owner/admin in the editor. Hidden tests
 * are the owner's own data, so they are shown — but large ones only as sizes.
 * This is never used for public endpoints.
 */
export function serializeTestCaseForOwner(tc: {
  id: string;
  input: string;
  expectedOutput: string;
  isSample: boolean;
  order: number;
}) {
  const inputBytes = Buffer.byteLength(tc.input);
  const outputBytes = Buffer.byteLength(tc.expectedOutput);
  const large = inputBytes + outputBytes > MAX_INLINE_TEST_BYTES;
  return {
    id: tc.id,
    isSample: tc.isSample,
    order: tc.order,
    inputBytes,
    outputBytes,
    input: large ? null : tc.input,
    expectedOutput: large ? null : tc.expectedOutput,
  };
}

export type OwnerTestCase = ReturnType<typeof serializeTestCaseForOwner>;
