import { json, parseBody, route, ApiError } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { verifySchema } from "@/lib/auth/schemas";
import { sha256 } from "@/lib/auth/tokens";

export const POST = route(async (req) => {
  const { token } = await parseBody(req, verifySchema);
  const row = await prisma.authToken.findUnique({ where: { tokenHash: sha256(token) } });
  if (!row || row.type !== "VERIFY_EMAIL" || row.usedAt || row.expiresAt < new Date()) {
    throw new ApiError(400, "invalid_token", "This verification link is invalid or has expired");
  }
  await prisma.$transaction([
    prisma.user.update({ where: { id: row.userId }, data: { emailVerified: new Date() } }),
    prisma.authToken.update({ where: { id: row.id }, data: { usedAt: new Date() } }),
  ]);
  return json({ ok: true });
});
