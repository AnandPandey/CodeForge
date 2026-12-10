import { ApiError, json, parseBody, route, slugify, uniqueSlug } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { getCurrentUser, requireUser } from "@/lib/auth";
import { listContests } from "@/lib/contests";
import { contestCreateSchema } from "@/lib/validation";

export const GET = route(async (req) => {
  const viewer = await getCurrentUser();
  const url = new URL(req.url);
  const contests = await listContests(viewer, {
    q: url.searchParams.get("q")?.slice(0, 100) || undefined,
    mine: url.searchParams.get("mine") === "true",
  });
  return json({ contests });
});

export const POST = route(async (req) => {
  const user = await requireUser();
  const { slug, confirmRights, ...data } = await parseBody(req, contestCreateSchema);
  if (data.visibility === "PUBLIC" && user.role !== "ADMIN" && !confirmRights) {
    throw new ApiError(400, "rights_required", "Confirm you have permission to share this content publicly");
  }
  const finalSlug = await uniqueSlug(slug ?? slugify(data.title), async (s) =>
    Boolean(await prisma.contest.findUnique({ where: { slug: s }, select: { id: true } })),
  );
  const contest = await prisma.contest.create({ data: { ...data, slug: finalSlug, ownerId: user.id } });
  return json({ contest }, 201);
});
