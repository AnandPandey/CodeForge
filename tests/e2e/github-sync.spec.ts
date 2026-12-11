/**
 * End-to-end GitHub sync against the REAL GitHub API and the running app.
 * Skipped unless GITHUB_TEST_TOKEN and GITHUB_TEST_REPO (owner/name of a repo the token can push to) are set.
 * The app stores the token encrypted (as the OAuth callback would); the OAuth redirect itself is
 * not exercised because it requires a registered OAuth App.
 */
import "dotenv/config";
import { expect, test, type APIRequestContext, type Page } from "@playwright/test";
import { randomBytes } from "node:crypto";
import { Client } from "pg";
import { encryptToken } from "../../lib/github/crypto";
import { signup, uniqueEmail } from "./helpers";

const TOKEN = process.env.GITHUB_TEST_TOKEN;
const REPO = process.env.GITHUB_TEST_REPO;
test.skip(!TOKEN || !REPO, "needs GITHUB_TEST_TOKEN and GITHUB_TEST_REPO");

// Plain SQL: Playwright's CommonJS loader cannot import the generated Prisma client.
const db = new Client({ connectionString: process.env.DATABASE_URL });
const q = async <T = Record<string, unknown>>(sql: string, params: unknown[] = []) => (await db.query(sql, params)).rows as T[];
const count = async (sql: string, params: unknown[]) => Number((await q<{ n: string }>(sql, params))[0].n);
const [OWNER, NAME] = (REPO ?? "/").split("/");

const TWO_SUM = (marker: string) => `class Solution:\n    def twoSum(self, nums, target):\n        # ${marker}\n        seen = {}\n        for i, x in enumerate(nums):\n            if target - x in seen:\n                return [seen[target - x], i]\n            seen[x] = i\n        return []\n`;
const CONTAINS = (marker: string) => `class Solution:\n    # ${marker}\n    def containsDuplicate(self, nums):\n        return len(set(nums)) != len(nums)\n`;
const ANAGRAM = (marker: string) => `class Solution:\n    # ${marker}\n    def isAnagram(self, s, t):\n        return sorted(s) == sorted(t)\n`;

async function ghFile(path: string) {
  const res = await fetch(`https://api.github.com/repos/${OWNER}/${NAME}/contents/${path}`, { headers: { authorization: `Bearer ${TOKEN}`, accept: "application/vnd.github+json", "user-agent": "codeforge-test" } });
  if (res.status === 404) return null;
  return Buffer.from(((await res.json()) as { content: string }).content, "base64").toString("utf8");
}

async function submit(request: APIRequestContext, problemId: string, code: string) {
  const res = await request.post("/api/submissions", { data: { problemId, language: "PYTHON", code, kind: "SUBMIT" } });
  expect(res.status()).toBe(201);
  const { submission } = await res.json();
  expect(submission.status).toBe("ACCEPTED");
}

const status = async (request: APIRequestContext) => (await request.get("/api/github/status")).json();
async function waitFor<T>(request: APIRequestContext, pick: (s: Awaited<ReturnType<typeof status>>) => T | false, timeout = 60_000) {
  let last: unknown;
  await expect.poll(async () => (last = pick(await status(request))), { timeout, intervals: [1000] }).toBeTruthy();
  return last as T;
}

test.beforeAll(() => db.connect());
test.afterAll(() => db.end());

test("GitHub sync: auto-sync, in-place updates, manual sync, failure + retry, disconnect", async ({ page }) => {
  test.setTimeout(240_000);
  const email = uniqueEmail("gh");
  await signup(page, "GH Tester", email);
  const [user] = await q<{ id: string }>('SELECT id FROM "User" WHERE email = $1', [email]);
  const request = page.request;

  // Not connected yet.
  expect((await status(request)).connected).toBe(false);
  expect((await request.post("/api/github/sync", { data: { mode: "all" } })).status()).toBe(400);

  // Connect (as the OAuth callback would) with the token encrypted, and select the repository.
  await q(
    `INSERT INTO "GithubConnection" (id, "userId", "githubUserId", login, "tokenEncrypted", scopes, "repoOwner", "repoName", "repoPrivate", "repoBranch", "autoSync", "includeCustom", "updatedAt")
     VALUES ($1, $2, 1, $3, $4, 'repo', $5, $6, true, 'main', true, true, now())`,
    [randomBytes(12).toString("hex"), user.id, OWNER, encryptToken(TOKEN!), OWNER, NAME],
  );
  const s0 = await status(request);
  expect(s0.connected).toBe(true);
  expect(s0.repo.fullName).toBe(REPO);
  expect(JSON.stringify(s0)).not.toContain(TOKEN!); // the token never reaches the browser
  expect(JSON.stringify(s0)).not.toContain("tokenEncrypted");

  // The token is encrypted at rest.
  const [row] = await q<{ tokenEncrypted: string }>('SELECT "tokenEncrypted" FROM "GithubConnection" WHERE "userId" = $1', [user.id]);
  expect(row.tokenEncrypted).not.toContain(TOKEN!);
  expect(row.tokenEncrypted.startsWith("v1.")).toBe(true);

  // 1. Auto-sync: an accepted submission lands in the repo at <topic>/<problem>/solution.py.
  const marker1 = `v1-${Date.now()}`;
  await submit(request, "two-sum", TWO_SUM(marker1));
  await waitFor(request, (s) => s.counts.synced >= 1);
  expect(await ghFile("arrays-hashing/two-sum/solution.py")).toBe(TWO_SUM(marker1));
  expect(await ghFile("arrays-hashing/two-sum/README.md")).toContain("Two Sum");
  expect(await ghFile("README.md")).toContain("Two Sum");

  // 2. A new accepted version updates the same file (one sync record, no duplicate).
  const marker2 = `v2-${Date.now()}`;
  await submit(request, "two-sum", TWO_SUM(marker2));
  await expect.poll(async () => ghFile("arrays-hashing/two-sum/solution.py"), { timeout: 60_000, intervals: [1000] }).toBe(TWO_SUM(marker2));
  expect(await count(`SELECT count(*) n FROM "GithubSync" s JOIN "Problem" p ON p.id = s."problemId" WHERE s."userId" = $1 AND p.slug = 'two-sum'`, [user.id])).toBe(1);

  // 3. With auto-sync off, accepted solutions wait; manual "sync past solutions" pushes them.
  expect((await request.patch("/api/github/settings", { data: { autoSync: false } })).ok()).toBe(true);
  const cdSolution = CONTAINS(`cd-${Date.now()}`);
  await submit(request, "contains-duplicate", cdSolution);
  await new Promise((r) => setTimeout(r, 4000));
  const s1 = await status(request);
  expect(s1.counts.notSynced).toBe(1);
  // The repository is shared between runs, so check this run's version is not there yet (not that the file is absent).
  expect(await ghFile("arrays-hashing/contains-duplicate/solution.py")).not.toBe(cdSolution);
  const manual = await (await request.post("/api/github/sync", { data: { mode: "all" } })).json();
  expect(manual).toMatchObject({ failed: 0, total: 1 });
  expect(await ghFile("arrays-hashing/contains-duplicate/solution.py")).toBe(cdSolution);
  expect((await status(request)).counts).toMatchObject({ synced: 2, notSynced: 0, failed: 0 });
  // Syncing again has nothing to do.
  expect(await (await request.post("/api/github/sync", { data: { mode: "all" } })).json()).toMatchObject({ total: 0 });

  // 4. A revoked token is reported with a clear message; retry works once the token is valid again.
  await q('UPDATE "GithubConnection" SET "tokenEncrypted" = $1, "autoSync" = true WHERE "userId" = $2', [encryptToken("gho_revoked_token"), user.id]);
  const anagramSolution = ANAGRAM(`an-${Date.now()}`);
  await submit(request, "valid-anagram", anagramSolution);
  const failed = await waitFor(request, (s) => s.counts.failed >= 1 && s);
  expect(failed.failures[0].error).toMatch(/Reconnect/);
  expect(failed.failures[0].problem.slug).toBe("valid-anagram");
  expect(await ghFile("arrays-hashing/valid-anagram/solution.py")).not.toBe(anagramSolution);
  await q('UPDATE "GithubConnection" SET "tokenEncrypted" = $1 WHERE "userId" = $2', [encryptToken(TOKEN!), user.id]);
  const retry = await (await request.post("/api/github/sync", { data: { mode: "failed" } })).json();
  expect(retry).toMatchObject({ failed: 0, total: 1 });
  expect(await ghFile("arrays-hashing/valid-anagram/solution.py")).toBe(anagramSolution);
  expect((await status(request)).counts.failed).toBe(0);

  // 5. The settings page renders the real status.
  await page.goto("/settings/github");
  await expect(page.getByText(`Connected as ${OWNER}`)).toBeVisible();
  await expect(page.getByRole("link", { name: new RegExp(REPO!) })).toBeVisible();

  // 6. Disconnect removes the token and the sync records.
  const dis = await (await request.post("/api/github/disconnect")).json();
  expect(dis.disconnected).toBe(true);
  expect(await count('SELECT count(*) n FROM "GithubConnection" WHERE "userId" = $1', [user.id])).toBe(0);
  expect(await count('SELECT count(*) n FROM "GithubSync" WHERE "userId" = $1', [user.id])).toBe(0);
  expect((await status(request)).connected).toBe(false);
});

test("GitHub endpoints require sign-in and keep users apart", async ({ browser, request }) => {
  expect((await request.get("/api/github/status")).status()).toBe(401);
  expect((await request.post("/api/github/sync", { data: { mode: "all" } })).status()).toBe(401);
  expect((await request.post("/api/github/disconnect")).status()).toBe(401);
  expect((await request.get("/api/github/connect", { maxRedirects: 0 })).status()).toBe(401);
  const page: Page = await browser.newPage();
  await signup(page, "Other", uniqueEmail("gh-other"));
  expect((await status(page.request)).connected).toBe(false);
  // A callback with a missing/forged state is rejected.
  const cb = await page.request.get("/api/github/callback?code=x&state=forged", { maxRedirects: 0 });
  expect(cb.status()).toBe(307);
  expect(cb.headers().location).toContain("error=state");
});
