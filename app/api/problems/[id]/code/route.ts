import { randomUUID } from "node:crypto";
import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireVisibleProblem } from "@/lib/access";
import { savedCodeSchema } from "@/lib/validation";

type Ctx = { params: Promise<{ id: string }> };

/** The signed-in user's saved drafts for this problem. */
export const GET = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireVisibleProblem(user, (await params).id);
  const state = await prisma.userProblemState.findUnique({
    where: { userId_problemId: { userId: user.id, problemId } },
    select: { savedCode: true, updatedAt: true },
  });
  return json({ savedCode: state?.savedCode ?? {}, updatedAt: state?.updatedAt ?? null });
});

/**
 * Saves the draft for one language. A single atomic upsert merges into the JSON
 * map so concurrent autosaves for different languages cannot overwrite each other.
 */
export const PUT = route<Ctx>(async (req, { params }) => {
  const user = await requireUser();
  const { id: problemId } = await requireVisibleProblem(user, (await params).id);
  const { language, code } = await parseBody(req, savedCodeSchema);
  await prisma.$executeRaw`
    INSERT INTO "UserProblemState" ("id", "userId", "problemId", "savedCode", "createdAt", "updatedAt")
    VALUES (${randomUUID()}, ${user.id}, ${problemId}, jsonb_build_object(${language}::text, ${code}::text), now(), now())
    ON CONFLICT ("userId", "problemId") DO UPDATE
    SET "savedCode" = "UserProblemState"."savedCode" || EXCLUDED."savedCode", "updatedAt" = now()`;
  return json({ saved: true, language });
});
