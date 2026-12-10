import { ApiError, json, notFound, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";

type Ctx = { params: Promise<{ slug: string; itemId: string }> };

/** Tick / untick an external (not hosted here) study-plan item. Linked items track solved status instead. */
async function item(ctx: Ctx) {
  const { slug, itemId } = await ctx.params;
  const it = await prisma.studyPlanItem.findFirst({
    where: { id: itemId, plan: { slug } },
    select: { id: true, problemId: true, plan: { select: { visibility: true, ownerId: true } } },
  });
  if (!it) throw notFound("Plan item");
  if (it.problemId) throw new ApiError(400, "linked_item", "This item is completed by solving its problem");
  return it;
}

export const PUT = route<Ctx>(async (_req, ctx) => {
  const user = await requireUser();
  const it = await item(ctx);
  if (it.plan.visibility !== "PUBLIC" && it.plan.ownerId !== user.id) throw notFound("Plan item");
  await prisma.studyPlanCheck.upsert({
    where: { userId_itemId: { userId: user.id, itemId: it.id } },
    create: { userId: user.id, itemId: it.id },
    update: {},
  });
  return json({ done: true });
});

export const DELETE = route<Ctx>(async (_req, ctx) => {
  const user = await requireUser();
  const it = await item(ctx);
  await prisma.studyPlanCheck.deleteMany({ where: { userId: user.id, itemId: it.id } });
  return json({ done: false });
});
