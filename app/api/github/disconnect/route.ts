import { json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { decryptToken } from "@/lib/github/crypto";
import { revokeGrant } from "@/lib/github/oauth";

/** Revokes the token at GitHub (best effort) and deletes it and the sync records. Files already in the repo are left alone. */
export const POST = route(async () => {
  const user = await requireUser();
  const conn = await prisma.githubConnection.findUnique({ where: { userId: user.id } });
  let revoked = false;
  if (conn) {
    try {
      revoked = await revokeGrant(decryptToken(conn.tokenEncrypted));
    } catch {
      /* token unreadable: just delete it */
    }
    await prisma.$transaction([prisma.githubSync.deleteMany({ where: { userId: user.id } }), prisma.githubConnection.delete({ where: { userId: user.id } })]);
  }
  return json({ disconnected: true, revokedAtGithub: revoked });
});
