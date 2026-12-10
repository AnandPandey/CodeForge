import { z } from "zod";
import { ApiError, json, parseBody, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { publicUserSelect, requireUser } from "@/lib/auth";
import { AUTH_PROVIDER } from "@/lib/auth/config";
import { hashPassword, verifyPassword } from "@/lib/auth/password";
import { passwordSchema } from "@/lib/auth/schemas";
import { languageSchema } from "@/lib/validation";

const profileSchema = z.object({
  name: z.string().trim().min(1).max(80).optional(),
  username: z
    .string()
    .trim()
    .toLowerCase()
    .regex(/^[a-z0-9_]{3,30}$/, "3–30 lowercase letters, digits or underscores")
    .nullish(),
  bio: z.string().trim().max(500).nullish(),
  preferredLanguage: languageSchema.optional(),
  currentPassword: z.string().max(128).optional(),
  newPassword: passwordSchema.optional(),
});

export const GET = route(async () => json({ user: await requireUser() }));

export const PATCH = route(async (req) => {
  const user = await requireUser();
  const { currentPassword, newPassword, ...data } = await parseBody(req, profileSchema);
  let passwordHash: string | undefined;
  if (newPassword) {
    if (AUTH_PROVIDER !== "local") throw new ApiError(400, "unsupported", "Change your password via the reset-password email");
    const row = await prisma.user.findUniqueOrThrow({ where: { id: user.id }, select: { passwordHash: true } });
    if (!row.passwordHash || !currentPassword || !(await verifyPassword(currentPassword, row.passwordHash))) {
      throw new ApiError(400, "invalid_password", "Current password is incorrect");
    }
    passwordHash = await hashPassword(newPassword);
  }
  if (data.username) {
    const taken = await prisma.user.findFirst({ where: { username: data.username, NOT: { id: user.id } }, select: { id: true } });
    if (taken) throw new ApiError(409, "username_taken", "That username is taken");
  }
  const updated = await prisma.user.update({
    where: { id: user.id },
    data: { ...data, ...(passwordHash ? { passwordHash } : {}) },
    select: publicUserSelect,
  });
  return json({ user: updated });
});
