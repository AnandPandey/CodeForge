import { prisma } from "@/lib/prisma";
import { listContestOptions } from "@/lib/contests";
import type { Viewer } from "@/lib/access";

/** Shared lookups for problem create/edit/import forms. */
export async function getEditorLookups(viewer: Viewer) {
  const [contests, topics] = await Promise.all([
    listContestOptions(viewer),
    prisma.topic.findMany({ orderBy: { order: "asc" }, select: { slug: true, name: true } }),
  ]);
  return { contests, topics };
}
