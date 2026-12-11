import { z } from "zod";
import { ApiError, json, parseBody, route } from "@/lib/api";
import { requireUser } from "@/lib/auth";
import { rateLimit } from "@/lib/rate-limit";
import { SyncConfigError, getConnection, repoOf, syncPast } from "@/lib/github/sync";
import { GithubError } from "@/lib/github/api";

const schema = z.object({ mode: z.enum(["all", "failed"]).default("all") });

/** Manual sync of past accepted solutions, or retry of the failed ones. */
export const POST = route(async (req) => {
  const user = await requireUser();
  rateLimit(`gh-sync:${user.id}`, 6, 60_000);
  const { mode } = await parseBody(req, schema);
  const conn = await getConnection(user.id);
  if (!conn) throw new ApiError(400, "not_connected", "Connect GitHub first");
  if (!repoOf(conn)) throw new ApiError(400, "no_repo", "Choose or create a solutions repository first");
  try {
    return json(await syncPast(user.id, mode));
  } catch (err) {
    if (err instanceof SyncConfigError) throw new ApiError(400, "sync_config", err.message);
    if (err instanceof GithubError) throw new ApiError(502, `github_${err.kind}`, err.message);
    throw err;
  }
});
