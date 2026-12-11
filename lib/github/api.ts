const API = "https://api.github.com";

export type GithubErrorKind = "auth" | "not_found" | "forbidden" | "conflict" | "validation" | "rate_limit" | "network" | "other";

/** An error from GitHub with a user-presentable message and a machine-readable kind. */
export class GithubError extends Error {
  constructor(
    public status: number,
    public kind: GithubErrorKind,
    message: string,
    public retryAfterSec?: number,
  ) {
    super(message);
  }
}

function classify(status: number, body: { message?: string } | null, headers: Headers): GithubError {
  const msg = body?.message ?? `GitHub returned ${status}`;
  if (status === 401) return new GithubError(status, "auth", "GitHub rejected the saved token (it may have been revoked). Reconnect your GitHub account.");
  if (status === 403 || status === 429) {
    const remaining = headers.get("x-ratelimit-remaining");
    const retry = Number(headers.get("retry-after")) || undefined;
    if (remaining === "0" || retry || /rate limit|abuse/i.test(msg)) {
      return new GithubError(status, "rate_limit", "GitHub rate limit reached. Try again in a few minutes.", retry);
    }
    return new GithubError(status, "forbidden", `GitHub denied access: ${msg}`);
  }
  if (status === 404) return new GithubError(status, "not_found", "GitHub could not find the repository (it may have been deleted or you lost access).");
  if (status === 409) return new GithubError(status, "conflict", `GitHub reported a conflict: ${msg}`);
  if (status === 422) return new GithubError(status, "validation", `GitHub rejected the request: ${msg}`);
  return new GithubError(status, "other", msg);
}

/** Minimal GitHub REST client. The token is only ever used here, server-side. */
export async function gh<T>(token: string, path: string, init: { method?: string; body?: unknown; headers?: Record<string, string> } = {}): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path.startsWith("http") ? path : `${API}${path}`, {
      method: init.method ?? "GET",
      headers: {
        accept: "application/vnd.github+json",
        authorization: `Bearer ${token}`,
        "x-github-api-version": "2022-11-28",
        "user-agent": "CodeForge",
        ...(init.body !== undefined ? { "content-type": "application/json" } : {}),
        ...init.headers,
      },
      body: init.body !== undefined ? JSON.stringify(init.body) : undefined,
      signal: AbortSignal.timeout(30_000),
    });
  } catch (err) {
    throw new GithubError(0, "network", `Could not reach GitHub: ${(err as Error).message}`);
  }
  if (res.status === 204) return undefined as T;
  const body = (await res.json().catch(() => null)) as (T & { message?: string }) | null;
  if (!res.ok) throw classify(res.status, body, res.headers);
  return body as T;
}

export type GithubRepo = {
  name: string;
  full_name: string;
  private: boolean;
  default_branch: string;
  owner: { login: string };
  permissions?: { push?: boolean; admin?: boolean };
  html_url: string;
};
