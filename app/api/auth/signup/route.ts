import { json, parseBody, route, ApiError } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { AUTH_PROVIDER, appUrl, isBootstrapAdmin } from "@/lib/auth/config";
import { hashPassword } from "@/lib/auth/password";
import { createSession } from "@/lib/auth/session";
import { newToken } from "@/lib/auth/tokens";
import { signupSchema } from "@/lib/auth/schemas";
import { supabaseServer } from "@/lib/auth/supabase";
import { sendMail } from "@/lib/mailer";
import { clientIp, rateLimit } from "@/lib/rate-limit";

export const POST = route(async (req) => {
  rateLimit(`signup:${clientIp(req)}`, 10, 60 * 60 * 1000);
  const { name, email, password } = await parseBody(req, signupSchema);

  if (AUTH_PROVIDER === "supabase") {
    const supabase = await supabaseServer();
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: { data: { name }, emailRedirectTo: `${appUrl()}/api/auth/callback?next=/dashboard` },
    });
    if (error) throw new ApiError(400, "signup_failed", error.message);
    return json({ ok: true, needsVerification: !data.session });
  }

  const exists = await prisma.user.findUnique({ where: { email }, select: { id: true } });
  if (exists) throw new ApiError(409, "email_taken", "An account with this email already exists");

  const user = await prisma.user.create({
    data: {
      email,
      name,
      passwordHash: await hashPassword(password),
      role: isBootstrapAdmin(email) ? "ADMIN" : "USER",
    },
    select: { id: true },
  });
  const { token, hash } = newToken();
  await prisma.authToken.create({
    data: { userId: user.id, type: "VERIFY_EMAIL", tokenHash: hash, expiresAt: new Date(Date.now() + 48 * 3600e3) },
  });
  const devLink = await sendMail(email, "Verify your CodeForge email", `${appUrl()}/verify-email?token=${token}`);
  await createSession(user.id);
  return json({ ok: true, needsVerification: false, devVerifyLink: devLink }, 201);
});
