import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireAdmin } from "@/lib/auth";
import { topicSchema } from "@/lib/admin-schemas";



export const GET = route(async () => {
  await requireAdmin();
  const topics = await prisma.topic.findMany({ orderBy: { order: "asc" }, include: { _count: { select: { problems: true } } } });
  return json({ topics });
});

export const POST = route(async (req) => {
  await requireAdmin();
  const topic = await prisma.topic.create({ data: await parseBody(req, topicSchema) });
  return json({ topic }, 201);
});
