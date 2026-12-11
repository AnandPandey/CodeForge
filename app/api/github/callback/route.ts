import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { timingSafeEqual } from "node:crypto";
import { connection } from "next/server";
import { appUrl } from "@/lib/auth/config";
import { getCurrentUser } from "@/lib/auth";
import { prisma } from "@/lib/prisma";
import { githubConfigured, encryptToken } from "@/lib/github/crypto";
import { STATE_COOKIE, exchangeCode, fetchViewer } from "@/lib/github/oauth";
import { GithubError } from "@/lib/github/api";

const back = (q: string) => NextResponse.redirect(`${appUrl()}/settings/github?${q}`);

/**
 * OAuth callback. Verifies the anti-CSRF `state` cookie, exchanges the code,
 * encrypts the token and stores it server-side. The token is never sent to the browser.
 */
export async function GET(req: Request) {
  await connection();
  const user = await getCurrentUser();
  if (!user) return NextResponse.redirect(`${appUrl()}/login?next=/settings/github`);
  if (!githubConfigured()) return back("error=not_configured");
  const url = new URL(req.url);
  const jar = await cookies();
  const expected = jar.get(STATE_COOKIE)?.value ?? "";
  jar.delete({ name: STATE_COOKIE, path: "/api/github" });
  const given = url.searchParams.get("state") ?? "";
  const ok = expected.length > 0 && expected.length === given.length && timingSafeEqual(Buffer.from(expected), Buffer.from(given));
  if (!ok) return back("error=state");
  if (url.searchParams.get("error")) return back("error=denied");
  const code = url.searchParams.get("code");
  if (!code) return back("error=no_code");
  try {
    const { token, scopes } = await exchangeCode(code);
    const viewer = await fetchViewer(token);
    const data = { githubUserId: viewer.id, login: viewer.login, tokenEncrypted: encryptToken(token), scopes };
    const existing = await prisma.githubConnection.findUnique({ where: { userId: user.id } });
    if (existing && existing.githubUserId !== viewer.id) {
      // Connecting a different GitHub account: the previous repo no longer applies.
      await prisma.$transaction([
        prisma.githubSync.deleteMany({ where: { userId: user.id } }),
        prisma.githubConnection.update({ where: { userId: user.id }, data: { ...data, repoOwner: null, repoName: null, repoPrivate: null, repoBranch: null } }),
      ]);
    } else {
      await prisma.githubConnection.upsert({ where: { userId: user.id }, create: { userId: user.id, ...data }, update: data });
    }
    return back("connected=1");
  } catch (err) {
    console.error("[github] callback failed", (err as Error).message);
    return back(`error=${err instanceof GithubError ? "github" : "failed"}`);
  }
}
