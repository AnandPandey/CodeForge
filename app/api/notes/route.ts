import { json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";

/** The user's notes, newest first, optionally filtered by text. */
export const GET = route(async (req) => {
  const user = await requireUser();
  const q = (new URL(req.url).searchParams.get("q") ?? "").trim().slice(0, 100);
  const notes = await prisma.problemNote.findMany({
    where: {
      userId: user.id,
      ...(q
        ? { OR: [{ content: { contains: q, mode: "insensitive" } }, { problem: { title: { contains: q, mode: "insensitive" } } }] }
        : {}),
    },
    orderBy: { updatedAt: "desc" },
    include: { problem: { select: { slug: true, title: true, difficulty: true } } },
    take: 200,
  });
  return json({ notes });
});
