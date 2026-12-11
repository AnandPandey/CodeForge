import { createHash, randomBytes } from "node:crypto";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { decryptToken, encryptToken, EncryptionConfigError } from "@/lib/github/crypto";
import { authorizeUrl, callbackUrl, exchangeCode, newState } from "@/lib/github/oauth";
import { problemDir, problemReadme, rootReadme, solutionFileName, solutionPath, type SyncProblem } from "@/lib/github/files";
import { commitFiles } from "@/lib/github/commit";
import { GithubError, gh } from "@/lib/github/api";

const KEY = randomBytes(32).toString("base64");

describe("token encryption (AES-256-GCM)", () => {
  beforeEach(() => vi.stubEnv("GITHUB_TOKEN_ENCRYPTION_KEY", KEY));
  afterEach(() => vi.unstubAllEnvs());

  it("round-trips and never stores the plaintext", () => {
    const stored = encryptToken("gho_secret_token_value");
    expect(stored).not.toContain("gho_secret");
    expect(stored.startsWith("v1.")).toBe(true);
    expect(decryptToken(stored)).toBe("gho_secret_token_value");
  });
  it("uses a fresh IV each time", () => {
    expect(encryptToken("same")).not.toBe(encryptToken("same"));
  });
  it("detects tampering", () => {
    const [v, iv, tag, data] = encryptToken("token").split(".");
    const flipped = Buffer.from(data, "base64url");
    flipped[0] ^= 1;
    expect(() => decryptToken([v, iv, tag, flipped.toString("base64url")].join("."))).toThrow();
    expect(() => decryptToken("garbage")).toThrow();
  });
  it("fails closed with a wrong or missing key", () => {
    const stored = encryptToken("token");
    vi.stubEnv("GITHUB_TOKEN_ENCRYPTION_KEY", randomBytes(32).toString("base64"));
    expect(() => decryptToken(stored)).toThrow();
    vi.stubEnv("GITHUB_TOKEN_ENCRYPTION_KEY", "");
    expect(() => encryptToken("x")).toThrow(EncryptionConfigError);
    vi.stubEnv("GITHUB_TOKEN_ENCRYPTION_KEY", "short");
    expect(() => encryptToken("x")).toThrow(/32 bytes/);
  });
  it("accepts a 64-character hex key", () => {
    vi.stubEnv("GITHUB_TOKEN_ENCRYPTION_KEY", randomBytes(32).toString("hex"));
    expect(decryptToken(encryptToken("t"))).toBe("t");
  });
});

describe("OAuth", () => {
  beforeEach(() => {
    vi.stubEnv("GITHUB_CLIENT_ID", "cid");
    vi.stubEnv("GITHUB_CLIENT_SECRET", "csecret");
    vi.stubEnv("APP_URL", "https://cf.example.com/");
  });
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.unstubAllGlobals();
  });

  it("builds the authorize URL with state, scope and callback", () => {
    const state = newState();
    const url = new URL(authorizeUrl(state));
    expect(url.origin + url.pathname).toBe("https://github.com/login/oauth/authorize");
    expect(url.searchParams.get("client_id")).toBe("cid");
    expect(url.searchParams.get("state")).toBe(state);
    expect(url.searchParams.get("scope")).toBe("repo");
    expect(url.searchParams.get("redirect_uri")).toBe("https://cf.example.com/api/github/callback");
    expect(callbackUrl()).toBe("https://cf.example.com/api/github/callback");
    expect(newState()).not.toBe(state);
  });
  it("exchanges a code for a token", async () => {
    const fetchMock = vi.fn(async () => new Response(JSON.stringify({ access_token: "gho_abc", scope: "repo", token_type: "bearer" }), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    expect(await exchangeCode("the-code")).toEqual({ token: "gho_abc", scopes: "repo" });
    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe("https://github.com/login/oauth/access_token");
    expect(JSON.parse(init.body as string)).toMatchObject({ client_id: "cid", client_secret: "csecret", code: "the-code" });
  });
  it("reports GitHub's error when the code is bad", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ error: "bad_verification_code", error_description: "The code passed is incorrect or expired." }), { status: 200 })));
    await expect(exchangeCode("x")).rejects.toThrow(/incorrect or expired/);
  });
});

describe("GitHub API errors", () => {
  afterEach(() => vi.unstubAllGlobals());
  const respond = (status: number, body: object, headers: Record<string, string> = {}) => vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(body), { status, headers })));

  it.each([
    [401, {}, {}, "auth", /Reconnect/],
    [404, {}, {}, "not_found", /could not find/],
    [403, { message: "API rate limit exceeded" }, { "x-ratelimit-remaining": "0" }, "rate_limit", /rate limit/],
    [403, { message: "Resource not accessible" }, {}, "forbidden", /denied/],
    [422, { message: "name already exists" }, {}, "validation", /already exists/],
  ])("maps %i to %s", async (status, body, headers, kind, message) => {
    respond(status as number, body as object, headers as Record<string, string>);
    const err = (await gh("t", "/x").catch((e) => e)) as GithubError;
    expect(err).toBeInstanceOf(GithubError);
    expect(err.kind).toBe(kind);
    expect(err.message).toMatch(message as RegExp);
  });
  it("maps network failures", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => { throw new Error("ENOTFOUND"); }));
    expect(await gh("t", "/x").catch((e) => e.kind)).toBe("network");
  });
  it("never puts the token in the error", async () => {
    respond(401, {});
    const err = (await gh("gho_supersecret", "/x").catch((e) => e)) as GithubError;
    expect(String(err.message)).not.toContain("gho_supersecret");
  });
});

const problem = (over: Partial<SyncProblem> = {}): SyncProblem => ({
  slug: "two-sum", title: "Two Sum", difficulty: "EASY", source: "CURATED", mode: "FUNCTION",
  topic: { slug: "arrays-hashing", name: "Arrays & Hashing" }, externalUrl: "https://leetcode.com/problems/two-sum/",
  difficultyEstimated: false, contest: null, ...over,
});

describe("repository layout", () => {
  it("organizes by topic and problem with the right extensions", () => {
    expect(solutionPath(problem(), "PYTHON")).toBe("arrays-hashing/two-sum/solution.py");
    expect(solutionPath(problem(), "CPP")).toBe("arrays-hashing/two-sum/solution.cpp");
    expect(solutionPath(problem(), "JAVASCRIPT")).toBe("arrays-hashing/two-sum/solution.js");
    expect(solutionPath(problem(), "JAVA")).toBe("arrays-hashing/two-sum/Solution.java");
    expect(solutionFileName({ mode: "STDIN_STDOUT" }, "JAVA")).toBe("Main.java");
  });
  it("puts contest and custom problems in their own folders", () => {
    const contest = { slug: "iupc-2025", title: "IUPC 2025", university: "Test U", year: 2025 };
    expect(problemDir(problem({ source: "CUSTOM", slug: "balanced-teams", contest, topic: null }))).toBe("contests/iupc-2025/balanced-teams");
    expect(problemDir(problem({ source: "CUSTOM", slug: "mine", contest: null, topic: null }))).toBe("custom/mine");
  });
  it("sanitizes path segments", () => {
    expect(problemDir(problem({ slug: "../../etc/passwd" }))).toBe("arrays-hashing/etc-passwd");
    expect(problemDir(problem({ slug: "A B/c" }))).toBe("arrays-hashing/a-b-c");
  });
  it("generates a problem README with real metrics and an index", () => {
    const readme = problemReadme(problem(), [
      { language: "PYTHON", code: "x", timeMs: 85, memoryKb: 36000, acceptedAt: new Date("2026-12-10T10:00:00Z") },
      { language: "JAVA", code: "y", timeMs: null, memoryKb: null, acceptedAt: new Date("2026-12-11T10:00:00Z") },
    ]);
    expect(readme).toContain("# Two Sum");
    expect(readme).toContain("**Difficulty:** Easy");
    expect(readme).toContain("| Python | [solution.py](./solution.py) | 85 ms | 35 MB | 2026-12-10 |");
    expect(readme).toContain("| Java | [Solution.java](./Solution.java) | n/a | n/a | 2026-12-11 |");
    const root = rootReadme("octocat", [{ problem: problem(), languages: ["PYTHON", "JAVA"] }, { problem: problem({ slug: "x", title: "Pipe | Title" }), languages: ["CPP"] }]);
    expect(root).toContain("# octocat's solutions");
    expect(root).toContain("2 accepted problems");
    expect(root).toContain("## Arrays & Hashing");
    expect(root).toContain("Pipe \\| Title");
    expect(root).toContain("Java, Python");
  });
  it("marks estimated difficulty", () => {
    expect(problemReadme(problem({ difficultyEstimated: true }), [])).toContain("Easy (estimated)");
  });
});

/** In-memory GitHub Git Data API: enough to verify the exact calls commitFiles makes. */
function fakeGithub(opts: { empty?: boolean; rejectRefOnce?: boolean } = {}) {
  type Commit = { sha: string; tree: string; parents: string[]; message: string };
  const files = new Map<string, string>();
  const trees = new Map<string, Map<string, string>>();
  const commits = new Map<string, Commit>();
  let head: string | null = null;
  let counter = 0;
  let rejectOnce = opts.rejectRefOnce ?? false;
  const log: string[] = [];
  const sha = (s: string) => createHash("sha1").update(s).digest("hex");
  const treeSha = (m: Map<string, string>) => sha(JSON.stringify([...m.entries()].sort()));
  const commit = (tree: Map<string, string>, parents: string[], message: string) => {
    const t = treeSha(tree);
    trees.set(t, new Map(tree));
    const c = { sha: sha(`c${counter++}${t}`), tree: t, parents, message };
    commits.set(c.sha, c);
    return c;
  };
  if (!opts.empty) {
    const c = commit(new Map([["README.md", "# init\n"]]), [], "init");
    head = c.sha;
  }
  const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status });
  vi.stubGlobal("fetch", vi.fn(async (url: string, init?: RequestInit) => {
    const path = url.replace("https://api.github.com", "");
    const method = init?.method ?? "GET";
    const body = init?.body ? JSON.parse(init.body as string) : undefined;
    log.push(`${method} ${path}`);
    if (method === "GET" && path.endsWith("/git/ref/heads/main")) return head ? json(200, { object: { sha: head } }) : json(404, { message: "Not Found" });
    if (method === "PUT" && path.endsWith("/contents/README.md")) {
      const c = commit(new Map([["README.md", Buffer.from(body.content, "base64").toString()]]), [], body.message);
      head = c.sha;
      return json(201, { commit: { sha: c.sha } });
    }
    const getCommit = path.match(/\/git\/commits\/([0-9a-f]+)$/);
    if (method === "GET" && getCommit) return json(200, { tree: { sha: commits.get(getCommit[1])!.tree } });
    if (method === "POST" && path.endsWith("/git/trees")) {
      const next = new Map(trees.get(body.base_tree)!);
      for (const e of body.tree) next.set(e.path, e.content);
      const t = treeSha(next);
      trees.set(t, next);
      return json(201, { sha: t });
    }
    if (method === "POST" && path.endsWith("/git/commits")) {
      const c = { sha: sha(`c${counter++}${body.tree}`), tree: body.tree, parents: body.parents, message: body.message };
      commits.set(c.sha, c);
      return json(201, { sha: c.sha });
    }
    if (method === "PATCH" && path.endsWith("/git/refs/heads/main")) {
      if (rejectOnce) {
        rejectOnce = false;
        return json(422, { message: "Update is not a fast forward" });
      }
      head = body.sha;
      files.clear();
      for (const [p, c] of trees.get(commits.get(head!)!.tree)!) files.set(p, c);
      return json(200, {});
    }
    return json(500, { message: `unexpected ${method} ${path}` });
  }));
  return { log, files: () => new Map(trees.get(commits.get(head!)!.tree)!), commitCount: () => commits.size, head: () => head, commits };
}

describe("commitFiles (Git Data API)", () => {
  afterEach(() => vi.unstubAllGlobals());
  const repo = { owner: "me", name: "sol", branch: "main" };

  it("writes many files in one commit", async () => {
    const gh = fakeGithub();
    const before = gh.commitCount();
    const r = await commitFiles("t", repo, [{ path: "a/solution.py", content: "1\n" }, { path: "a/README.md", content: "# a\n" }, { path: "README.md", content: "# index\n" }], "Sync");
    expect(r.changed).toBe(true);
    expect(gh.commitCount() - before).toBe(1);
    expect([...gh.files().keys()].sort()).toEqual(["README.md", "a/README.md", "a/solution.py"]);
    expect(gh.commits.get(gh.head()!)!.message).toBe("Sync");
  });
  it("updates an existing path in place instead of creating a duplicate", async () => {
    const gh = fakeGithub();
    await commitFiles("t", repo, [{ path: "a/solution.py", content: "v1\n" }], "one");
    const sizeAfterFirst = gh.files().size;
    await commitFiles("t", repo, [{ path: "a/solution.py", content: "v2\n" }], "two");
    expect(gh.files().size).toBe(sizeAfterFirst);
    expect(gh.files().get("a/solution.py")).toBe("v2\n");
  });
  it("makes no commit when nothing changed", async () => {
    const gh = fakeGithub();
    await commitFiles("t", repo, [{ path: "a/solution.py", content: "same\n" }], "one");
    const count = gh.commitCount();
    const r = await commitFiles("t", repo, [{ path: "a/solution.py", content: "same\n" }], "again");
    expect(r).toEqual({ commitSha: null, changed: false });
    expect(gh.commitCount()).toBe(count);
  });
  it("bootstraps an empty repository", async () => {
    const gh = fakeGithub({ empty: true });
    const r = await commitFiles("t", repo, [{ path: "t/p/solution.py", content: "x\n" }], "first");
    expect(r.changed).toBe(true);
    expect(gh.files().has("t/p/solution.py")).toBe(true);
    expect(gh.log.some((l) => l.startsWith("PUT") && l.endsWith("/contents/README.md"))).toBe(true);
  });
  it("retries once when the branch moved underneath it", async () => {
    const gh = fakeGithub({ rejectRefOnce: true });
    const r = await commitFiles("t", repo, [{ path: "p.py", content: "x\n" }], "m");
    expect(r.changed).toBe(true);
    expect(gh.files().get("p.py")).toBe("x\n");
  });
  it("uses the Bearer token and the pinned API version", async () => {
    fakeGithub();
    await commitFiles("gho_tok", repo, [{ path: "p.py", content: "x\n" }], "m");
    const calls = (globalThis.fetch as unknown as { mock: { calls: [string, RequestInit][] } }).mock.calls;
    expect((calls[0][1].headers as Record<string, string>).authorization).toBe("Bearer gho_tok");
    expect((calls[0][1].headers as Record<string, string>)["x-github-api-version"]).toBe("2022-11-28");
  });
});
