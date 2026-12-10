import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireEditableProblem } from "@/lib/access";
import { testCaseReorderSchema } from "@/lib/validation";

type Ctx = { params: Promise<{ id: string }> };

/** Sets test order to the given id sequence (ids not in this problem are ignored). */
export const POST = route<Ctx>(async (req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireEditableProblem(user, (await params).id);
  const { order } = await parseBody(req, testCaseReorderSchema);
  await prisma.$transaction(
    order.map((id, i) => prisma.testCase.updateMany({ where: { id, problemId }, data: { order: i } })),
  );
  return json({ ok: true });
});
