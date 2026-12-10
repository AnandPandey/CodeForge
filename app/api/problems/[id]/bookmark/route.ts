import { json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireVisibleProblem } from "@/lib/access";

type Ctx = { params: Promise<{ id: string }> };

export const PUT = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireVisibleProblem(user, (await params).id);
  await prisma.bookmark.upsert({
    where: { userId_problemId: { userId: user.id, problemId } },
    create: { userId: user.id, problemId },
    update: {},
  });
  return json({ bookmarked: true });
});

export const DELETE = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireVisibleProblem(user, (await params).id);
  await prisma.bookmark.deleteMany({ where: { userId: user.id, problemId } });
  return json({ bookmarked: false });
});
