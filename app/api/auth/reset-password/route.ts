import { json, parseBody, route, ApiError } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { AUTH_PROVIDER } from "@/lib/auth/config";
import { hashPassword } from "@/lib/auth/password";
import { createSession, destroyAllSessions } from "@/lib/auth/session";
import { resetSchema } from "@/lib/auth/schemas";
import { supabaseServer } from "@/lib/auth/supabase";
import { sha256 } from "@/lib/auth/tokens";

export const POST = route(async (req) => {
  const { token, password } = await parseBody(req, resetSchema);

  if (AUTH_PROVIDER === "supabase") {
    // The recovery link signed the user in via /api/auth/callback.
    const supabase = await supabaseServer();
    const { error } = await supabase.auth.updateUser({ password });
    if (error) throw new ApiError(400, "reset_failed", error.message);
    return json({ ok: true });
  }

  if (!token) throw new ApiError(400, "invalid_token", "Reset link is missing its token");
  const row = await prisma.authToken.findUnique({ where: { tokenHash: sha256(token) } });
  if (!row || row.type !== "RESET_PASSWORD" || row.usedAt || row.expiresAt < new Date()) {
    throw new ApiError(400, "invalid_token", "This reset link is invalid or has expired");
  }
  await prisma.$transaction([
    prisma.user.update({ where: { id: row.userId }, data: { passwordHash: await hashPassword(password) } }),
    prisma.authToken.update({ where: { id: row.id }, data: { usedAt: new Date() } }),
  ]);
  await destroyAllSessions(row.userId);
  await createSession(row.userId);
  return json({ ok: true });
});
