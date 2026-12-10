import "server-only";
import { cache } from "react";
import { redirect } from "next/navigation";
import { prisma } from "@/lib/prisma";
import { ApiError } from "@/lib/api";
import { AUTH_PROVIDER, isBootstrapAdmin } from "./config";
import { sessionUserId } from "./session";
import { supabaseServer } from "./supabase";

/** Fields of the signed-in user that are safe to use anywhere (no password hash). */
export const publicUserSelect = {
  id: true,
  email: true,
  name: true,
  username: true,
  bio: true,
  role: true,
  emailVerified: true,
  preferredLanguage: true,
  createdAt: true,
} as const;

export type CurrentUser = {
  id: string;
  email: string;
  name: string | null;
  username: string | null;
  bio: string | null;
  role: "USER" | "ADMIN";
  emailVerified: Date | null;
  preferredLanguage: "JAVA" | "PYTHON" | "CPP" | "JAVASCRIPT";
  createdAt: Date;
};

async function loadSupabaseUser(): Promise<CurrentUser | null> {
  const supabase = await supabaseServer();
  const { data } = await supabase.auth.getUser();
  const authUser = data.user;
  if (!authUser?.email) return null;
  // Map the Supabase identity onto our own User row (created on first sight).
  const existing = await prisma.user.findFirst({
    where: { OR: [{ authId: authUser.id }, { email: authUser.email.toLowerCase() }] },
    select: { ...publicUserSelect, authId: true },
  });
  const verified = authUser.email_confirmed_at ? new Date(authUser.email_confirmed_at) : null;
  if (existing) {
    if (existing.authId !== authUser.id || (!existing.emailVerified && verified)) {
      await prisma.user.update({
        where: { id: existing.id },
        data: { authId: authUser.id, emailVerified: existing.emailVerified ?? verified },
      });
    }
    const user: CurrentUser = { ...existing };
    delete (user as Partial<typeof existing>).authId;
    return { ...user, emailVerified: user.emailVerified ?? verified };
  }
  return prisma.user.create({
    data: {
      email: authUser.email.toLowerCase(),
      authId: authUser.id,
      name: (authUser.user_metadata?.name as string | undefined) ?? null,
      role: isBootstrapAdmin(authUser.email) ? "ADMIN" : "USER",
      emailVerified: verified,
    },
    select: publicUserSelect,
  });
}

/** The signed-in user for this request, or null for guests. Cached per request. */
export const getCurrentUser = cache(async (): Promise<CurrentUser | null> => {
  if (AUTH_PROVIDER === "supabase") return loadSupabaseUser();
  const userId = await sessionUserId();
  if (!userId) return null;
  return prisma.user.findUnique({ where: { id: userId }, select: publicUserSelect });
});

/** For API routes: the signed-in user or a 401. */
export async function requireUser() {
  const user = await getCurrentUser();
  if (!user) throw new ApiError(401, "unauthorized", "Sign in to continue");
  return user;
}

/** For API routes: an admin or a 403. */
export async function requireAdmin() {
  const user = await requireUser();
  if (user.role !== "ADMIN") throw new ApiError(403, "forbidden", "Admin access required");
  return user;
}

/** For pages: the signed-in user, or a redirect to the login page. */
export async function requireUserPage(next: string) {
  const user = await getCurrentUser();
  if (!user) redirect(`/login?next=${encodeURIComponent(next)}`);
  return user;
}

export async function requireAdminPage(next: string) {
  const user = await requireUserPage(next);
  if (user.role !== "ADMIN") redirect("/dashboard");
  return user;
}
