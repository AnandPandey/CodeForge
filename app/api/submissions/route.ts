import { after } from "next/server";
import { json, parseBody, parseQuery, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireVisibleProblem } from "@/lib/access";
import { judgeSubmission } from "@/lib/judge/run";
import { rateLimit } from "@/lib/rate-limit";
import { autoSyncSubmission } from "@/lib/github/sync";
import { submissionCreateSchema, submissionQuerySchema } from "@/lib/validation";

/** The signed-in user's own submissions only. */
export const GET = route(async (req) => {
  const user = await requireUser();
  const { problemId, status, kind, limit, cursor } = parseQuery(req, submissionQuerySchema);
  const rows = await prisma.submission.findMany({
    where: {
      userId: user.id,
      problemId: problemId ? (await requireVisibleProblem(user, problemId)).id : undefined,
      status,
      kind,
    },
    orderBy: [{ createdAt: "desc" }, { id: "desc" }],
    take: limit + 1,
    ...(cursor ? { cursor: { id: cursor }, skip: 1 } : {}),
    select: {
      id: true,
      kind: true,
      language: true,
      status: true,
      passedCount: true,
      totalCount: true,
      timeMs: true,
      memoryKb: true,
      createdAt: true,
      completedAt: true,
      problem: { select: { id: true, slug: true, title: true } },
    },
  });
  const hasMore = rows.length > limit;
  const submissions = hasMore ? rows.slice(0, limit) : rows;
  return json({ submissions, nextCursor: hasMore ? submissions.at(-1)!.id : null });
});

/**
 * Run (samples or custom input) or Submit (every test). Judged synchronously
 * by the self-hosted judge; the stored submission is returned.
 */
export const POST = route(async (req) => {
  const user = await requireUser();
  const body = await parseBody(req, submissionCreateSchema);
  const kind = body.kind ?? "SUBMIT";
  rateLimit(`judge:${user.id}`, 12, 60_000);
  if (kind === "SUBMIT") rateLimit(`submit:${user.id}`, 6, 60_000);
  const { id: problemId } = await requireVisibleProblem(user, body.problemId);
  const id = await judgeSubmission({
    userId: user.id,
    problemId,
    language: body.language,
    code: body.code,
    kind,
    customInput: kind === "RUN" ? body.customInput : null,
  });
  const submission = await prisma.submission.findUniqueOrThrow({ where: { id } });
  // Accepted submissions are pushed to the user's GitHub repo (when connected and enabled) after the response is sent.
  if (kind === "SUBMIT" && submission.status === "ACCEPTED") after(() => autoSyncSubmission(user.id, problemId));
  return json({ submission }, 201);
});
