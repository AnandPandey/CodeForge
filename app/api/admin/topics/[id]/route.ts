import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireAdmin } from "@/lib/auth";
import { topicSchema } from "@/lib/admin-schemas";

type Ctx = { params: Promise<{ id: string }> };

export const PATCH = route<Ctx>(async (req, { params }) => {
  await requireAdmin();
  const topic = await prisma.topic.update({ where: { id: (await params).id }, data: await parseBody(req, topicSchema.partial()) });
  return json({ topic });
});

export const DELETE = route<Ctx>(async (_req, { params }) => {
  await requireAdmin();
  await prisma.topic.delete({ where: { id: (await params).id } });
  return json({ deleted: true });
});
