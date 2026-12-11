import { z } from "zod";
import { ApiError, json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";

const schema = z.object({ autoSync: z.boolean().optional(), includeCustom: z.boolean().optional() });

export const PATCH = route(async (req) => {
  const user = await requireUser();
  const data = await parseBody(req, schema);
  const conn = await prisma.githubConnection.findUnique({ where: { userId: user.id }, select: { id: true } });
  if (!conn) throw new ApiError(400, "not_connected", "Connect GitHub first");
  const updated = await prisma.githubConnection.update({ where: { userId: user.id }, data, select: { autoSync: true, includeCustom: true } });
  return json(updated);
});
