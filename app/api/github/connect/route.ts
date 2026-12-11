import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { ApiError, route } from "@/lib/api";
import { requireUser } from "@/lib/auth";
import { githubConfigured } from "@/lib/github/crypto";
import { STATE_COOKIE, authorizeUrl, newState } from "@/lib/github/oauth";

/** Starts the GitHub OAuth flow for the signed-in user. */
export const GET = route(async () => {
  await requireUser();
  if (!githubConfigured()) {
    throw new ApiError(503, "github_not_configured", "GitHub integration is not configured on this server (GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET, GITHUB_TOKEN_ENCRYPTION_KEY)");
  }
  const state = newState();
  (await cookies()).set(STATE_COOKIE, state, { httpOnly: true, sameSite: "lax", secure: process.env.NODE_ENV === "production", path: "/api/github", maxAge: 600 });
  return NextResponse.redirect(authorizeUrl(state));
});
