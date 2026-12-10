import { json, notFound, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";

type Ctx = { params: Promise<{ id: string }> };

export const GET = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const submission = await prisma.submission.findFirst({
    where: { id: (await params).id, userId: user.id },
    include: { problem: { select: { id: true, slug: true, title: true } } },
  });
  if (!submission) throw notFound("Submission");
  return json({ submission });
});
