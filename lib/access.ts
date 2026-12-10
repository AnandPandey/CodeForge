import { ApiError, notFound } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import type { Prisma } from "@/app/generated/prisma/client";

/** The minimum we need to know about the viewer for authorization. */
export type Viewer = { id: string; role: "USER" | "ADMIN" } | null;

export const isAdmin = (v: Viewer) => v?.role === "ADMIN";

/**
 * Problems a viewer may see: published public problems, plus their own
 * (including private drafts). This applies to admins too: users' private
 * problems stay private. Admins manage curated/public content instead.
 */
export function visibleProblemWhere(viewer: Viewer): Prisma.ProblemWhereInput {
  const pub: Prisma.ProblemWhereInput = { visibility: "PUBLIC", isDraft: false };
  return viewer ? { OR: [pub, { ownerId: viewer.id }] } : pub;
}

export function visibleContestWhere(viewer: Viewer): Prisma.ContestWhereInput {
  return viewer ? { OR: [{ visibility: "PUBLIC" }, { ownerId: viewer.id }] } : { visibility: "PUBLIC" };
}

export const byIdOrSlug = (key: string) => ({ OR: [{ id: key }, { slug: key }] });

/** Finds a problem the viewer may see (404 otherwise, so private problems are not revealed). */
export async function requireVisibleProblem(viewer: Viewer, key: string) {
  const problem = await prisma.problem.findFirst({
    where: { AND: [byIdOrSlug(key), visibleProblemWhere(viewer)] },
    select: { id: true, ownerId: true, source: true },
  });
  if (!problem) throw notFound("Problem");
  return problem;
}

export function canEditProblem(viewer: Viewer, p: { ownerId: string | null; source: string }) {
  if (!viewer) return false;
  // Admins manage curated problems and moderate public ones (they can only reach public or own problems).
  if (isAdmin(viewer)) return true;
  return p.source === "CUSTOM" && p.ownerId === viewer.id;
}

/** Finds a problem the viewer may edit. Viewers who can see but not edit get 403. */
export async function requireEditableProblem(viewer: Viewer, key: string) {
  const problem = await requireVisibleProblem(viewer, key);
  if (!canEditProblem(viewer, problem)) throw new ApiError(403, "forbidden", "You cannot edit this problem");
  return problem;
}

export async function requireVisibleContest(viewer: Viewer, key: string) {
  const contest = await prisma.contest.findFirst({
    where: { AND: [byIdOrSlug(key), visibleContestWhere(viewer)] },
  });
  if (!contest) throw notFound("Contest");
  return contest;
}

export function canEditContest(viewer: Viewer, c: { ownerId: string | null }) {
  return Boolean(viewer && (isAdmin(viewer) || (c.ownerId && c.ownerId === viewer.id)));
}

export async function requireEditableContest(viewer: Viewer, key: string) {
  const contest = await requireVisibleContest(viewer, key);
  if (!canEditContest(viewer, contest)) throw new ApiError(403, "forbidden", "You cannot edit this contest");
  return contest;
}
