import { ApiError, json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { decryptToken } from "@/lib/github/crypto";
import { listWritableRepos } from "@/lib/github/commit";

/** Repositories the user can push to, for the "select existing repository" option. */
export const GET = route(async () => {
  const user = await requireUser();
  const conn = await prisma.githubConnection.findUnique({ where: { userId: user.id } });
  if (!conn) throw new ApiError(400, "not_connected", "Connect GitHub first");
  return json({ repos: await listWritableRepos(decryptToken(conn.tokenEncrypted)) });
});
