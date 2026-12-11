import { z } from "zod";
import { ApiError, json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { decryptToken } from "@/lib/github/crypto";
import { GithubError } from "@/lib/github/api";
import { createRepo, getRepo } from "@/lib/github/commit";

const nameSchema = z.string().trim().regex(/^[A-Za-z0-9._-]{1,100}$/, "Use letters, digits, '.', '_' or '-'");

const schema = z.discriminatedUnion("mode", [
  /** Visibility defaults to private; public must be requested explicitly. */
  z.object({ mode: z.literal("create"), name: nameSchema, visibility: z.enum(["private", "public"]).default("private") }),
  z.object({ mode: z.literal("select"), owner: nameSchema, name: nameSchema }),
]);

/** Creates a dedicated solutions repository or selects an existing one the user can push to. */
export const POST = route(async (req) => {
  const user = await requireUser();
  const conn = await prisma.githubConnection.findUnique({ where: { userId: user.id } });
  if (!conn) throw new ApiError(400, "not_connected", "Connect GitHub first");
  const token = decryptToken(conn.tokenEncrypted);
  const body = await parseBody(req, schema);
  let repo;
  if (body.mode === "create") {
    try {
      repo = await createRepo(token, body.name, body.visibility !== "public", "My accepted solutions, synced from CodeForge");
    } catch (err) {
      if (err instanceof GithubError && err.kind === "validation") throw new ApiError(409, "repo_exists", "A repository with that name already exists, or the name is not allowed. Choose another name or select the existing repository.");
      throw err;
    }
  } else {
    repo = await getRepo(token, body.owner, body.name);
    if (!repo.permissions?.push) throw new ApiError(403, "no_push_access", "You do not have push access to that repository");
  }
  await prisma.$transaction([
    // A different repository means previous sync records no longer describe it.
    prisma.githubSync.deleteMany({ where: { userId: user.id } }),
    prisma.githubConnection.update({
      where: { userId: user.id },
      data: { repoOwner: repo.owner.login, repoName: repo.name, repoPrivate: repo.private, repoBranch: repo.default_branch },
    }),
  ]);
  return json({ repo: { fullName: repo.full_name, private: repo.private, url: repo.html_url, defaultBranch: repo.default_branch } }, body.mode === "create" ? 201 : 200);
});
