import { json, parseBody, route } from "@/lib/api";
import { requireAdmin } from "@/lib/auth";
import { collectionSchema, saveCollection } from "@/lib/collection-write";

/**
 * Admin: create or replace a public platform list/plan (e.g. an imported
 * CodeForge 250 list the admin is allowed to use). Members must already exist.
 */
export const POST = route(async (req) => {
  const user = await requireAdmin();
  const body = await parseBody(req, collectionSchema);
  return json({ collection: await saveCollection(user, { ...body, platform: true }) }, 201);
});
