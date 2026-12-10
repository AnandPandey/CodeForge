import { json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { AUTH_PROVIDER, appUrl } from "@/lib/auth/config";
import { forgotSchema } from "@/lib/auth/schemas";
import { supabaseServer } from "@/lib/auth/supabase";
import { newToken } from "@/lib/auth/tokens";
import { sendMail } from "@/lib/mailer";
import { clientIp, rateLimit } from "@/lib/rate-limit";

/** Always answers the same way so the endpoint cannot be used to discover accounts. */
export const POST = route(async (req) => {
  rateLimit(`forgot:${clientIp(req)}`, 5, 15 * 60 * 1000);
  const { email } = await parseBody(req, forgotSchema);

  if (AUTH_PROVIDER === "supabase") {
    const supabase = await supabaseServer();
    await supabase.auth.resetPasswordForEmail(email, {
      redirectTo: `${appUrl()}/api/auth/callback?next=/reset-password`,
    });
    return json({ ok: true });
  }

  const user = await prisma.user.findUnique({ where: { email }, select: { id: true, passwordHash: true } });
  let devResetLink: string | undefined;
  if (user?.passwordHash) {
    const { token, hash } = newToken();
    await prisma.authToken.create({
      data: { userId: user.id, type: "RESET_PASSWORD", tokenHash: hash, expiresAt: new Date(Date.now() + 3600e3) },
    });
    devResetLink = await sendMail(email, "Reset your CodeForge password", `${appUrl()}/reset-password?token=${token}`);
  }
  return json({ ok: true, devResetLink });
});
