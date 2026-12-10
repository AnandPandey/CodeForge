import { json, parseBody, route, ApiError } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { AUTH_PROVIDER } from "@/lib/auth/config";
import { verifyPassword } from "@/lib/auth/password";
import { createSession } from "@/lib/auth/session";
import { loginSchema } from "@/lib/auth/schemas";
import { supabaseServer } from "@/lib/auth/supabase";
import { clientIp, rateLimit } from "@/lib/rate-limit";

const invalid = () => new ApiError(401, "invalid_credentials", "Incorrect email or password");

export const POST = route(async (req) => {
  const { email, password } = await parseBody(req, loginSchema);
  rateLimit(`login:${clientIp(req)}`, 20, 15 * 60 * 1000);
  rateLimit(`login:${email}`, 10, 15 * 60 * 1000);

  if (AUTH_PROVIDER === "supabase") {
    const supabase = await supabaseServer();
    const { error } = await supabase.auth.signInWithPassword({ email, password });
    if (error) throw new ApiError(401, "invalid_credentials", error.message);
    return json({ ok: true });
  }

  const user = await prisma.user.findUnique({ where: { email }, select: { id: true, passwordHash: true } });
  if (!user?.passwordHash) throw invalid();
  if (!(await verifyPassword(password, user.passwordHash))) throw invalid();
  await createSession(user.id);
  return json({ ok: true });
});
