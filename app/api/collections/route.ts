import { json, parseBody, route } from "@/lib/api";
import { requireUser } from "@/lib/auth";
import { collectionSchema, saveCollection } from "@/lib/collection-write";

/** A signed-in user creates (or replaces) a private custom study plan from problems they can see. */
export const POST = route(async (req) => {
  const user = await requireUser();
  const body = await parseBody(req, collectionSchema);
  return json({ collection: await saveCollection(user, { ...body, platform: false, kind: "PLAN" }) }, 201);
});
