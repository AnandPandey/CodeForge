import { ApiError, json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { getCurrentUser, requireUser } from "@/lib/auth";
import { requireEditableContest, requireVisibleContest } from "@/lib/access";
import { getContest } from "@/lib/contests";
import { contestUpdateSchema } from "@/lib/validation";

type Ctx = { params: Promise<{ id: string }> };

export const GET = route<Ctx>(async (_req, { params }) => {
  const viewer = await getCurrentUser();
  const contest = await getContest(viewer, (await requireVisibleContest(viewer, (await params).id)).id);
  return json({ contest });
});

export const PATCH = route<Ctx>(async (req, { params }) => {
  const user = await requireUser();
  const existing = await requireEditableContest(user, (await params).id);
  const { confirmRights, ...data } = await parseBody(req, contestUpdateSchema);
  if (data.visibility === "PUBLIC" && user.role !== "ADMIN" && !confirmRights) {
    throw new ApiError(400, "rights_required", "Confirm you have permission to share this content publicly");
  }
  const startTime = data.startTime !== undefined ? data.startTime : existing.startTime;
  const endTime = data.endTime !== undefined ? data.endTime : existing.endTime;
  if (startTime && endTime && endTime < startTime) {
    throw new ApiError(400, "validation_error", "endTime must be after startTime");
  }
  const contest = await prisma.contest.update({ where: { id: existing.id }, data });
  return json({ contest });
});

/** Deletes the contest and, via cascade, its problems, test cases, submissions and progress. */
export const DELETE = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const existing = await requireEditableContest(user, (await params).id);
  const problemsDeleted = await prisma.problem.count({ where: { contestId: existing.id } });
  await prisma.contest.delete({ where: { id: existing.id } });
  return json({ deleted: true, problemsDeleted });
});
