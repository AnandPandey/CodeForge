import { randomBytes } from "node:crypto";
import { appUrl } from "@/lib/auth/config";
import { GithubError, gh } from "./api";

/**
 * GitHub OAuth App flow. Scope "repo" is required to create/write private
 * repositories; it is the narrowest classic-OAuth scope that allows that.
 */
export const OAUTH_SCOPE = "repo";
export const STATE_COOKIE = "cf_gh_state";

export const callbackUrl = () => `${appUrl()}/api/github/callback`;

export function newState() {
  return randomBytes(24).toString("base64url");
}

export function authorizeUrl(state: string) {
  const p = new URLSearchParams({
    client_id: process.env.GITHUB_CLIENT_ID ?? "",
    redirect_uri: callbackUrl(),
    scope: OAUTH_SCOPE,
    state,
    allow_signup: "false",
  });
  return `https://github.com/login/oauth/authorize?${p}`;
}

/** Exchanges the one-time code for an access token. */
export async function exchangeCode(code: string): Promise<{ token: string; scopes: string }> {
  let res: Response;
  try {
    res = await fetch("https://github.com/login/oauth/access_token", {
      method: "POST",
      headers: { accept: "application/json", "content-type": "application/json", "user-agent": "CodeForge" },
      body: JSON.stringify({
        client_id: process.env.GITHUB_CLIENT_ID,
        client_secret: process.env.GITHUB_CLIENT_SECRET,
        code,
        redirect_uri: callbackUrl(),
      }),
      signal: AbortSignal.timeout(20_000),
    });
  } catch (err) {
    throw new GithubError(0, "network", `Could not reach GitHub: ${(err as Error).message}`);
  }
  const data = (await res.json().catch(() => null)) as { access_token?: string; scope?: string; error?: string; error_description?: string } | null;
  if (!res.ok || !data?.access_token) {
    throw new GithubError(res.status || 400, "auth", data?.error_description ?? "GitHub did not return an access token (the code may have expired). Try connecting again.");
  }
  return { token: data.access_token, scopes: data.scope ?? "" };
}

export const fetchViewer = (token: string) => gh<{ id: number; login: string; avatar_url: string }>(token, "/user");

/** Revokes the OAuth grant so the stored token stops working even if it leaked. Best effort. */
export async function revokeGrant(token: string) {
  const id = process.env.GITHUB_CLIENT_ID;
  const secret = process.env.GITHUB_CLIENT_SECRET;
  if (!id || !secret) return false;
  try {
    const res = await fetch(`https://api.github.com/applications/${id}/grant`, {
      method: "DELETE",
      headers: {
        accept: "application/vnd.github+json",
        authorization: `Basic ${Buffer.from(`${id}:${secret}`).toString("base64")}`,
        "content-type": "application/json",
        "user-agent": "CodeForge",
      },
      body: JSON.stringify({ access_token: token }),
      signal: AbortSignal.timeout(15_000),
    });
    return res.status === 204;
  } catch {
    return false;
  }
}
