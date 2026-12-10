import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireVisibleProblem } from "@/lib/access";
import { noteSchema } from "@/lib/validation";

type Ctx = { params: Promise<{ id: string }> };

export const GET = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireVisibleProblem(user, (await params).id);
  const note = await prisma.problemNote.findUnique({ where: { userId_problemId: { userId: user.id, problemId } } });
  return json({ content: note?.content ?? "", updatedAt: note?.updatedAt ?? null });
});

/** Saving an empty note deletes it. */
export const PUT = route<Ctx>(async (req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireVisibleProblem(user, (await params).id);
  const { content } = await parseBody(req, noteSchema);
  if (!content.trim()) {
    await prisma.problemNote.deleteMany({ where: { userId: user.id, problemId } });
    return json({ saved: true, deleted: true });
  }
  const note = await prisma.problemNote.upsert({
    where: { userId_problemId: { userId: user.id, problemId } },
    create: { userId: user.id, problemId, content },
    update: { content },
  });
  return json({ saved: true, updatedAt: note.updatedAt });
});
