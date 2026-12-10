import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";
import { chooseLanguage, setCode, signup, uniqueEmail } from "./helpers";

const SOLUTION = `import sys
d = sys.stdin.read().split()
n = int(d[0]); a = list(map(int, d[1:1 + n]))
t = sum(a); best = t
for m in range(1 << n):
    s = sum(a[i] for i in range(n) if m >> i & 1)
    best = min(best, abs(t - 2 * s))
print(best)
`;

// Passes both samples but is wrong in general.
const SAMPLE_HACK = `import sys
d = sys.stdin.read().split()
print(0 if d[0] == "4" else 8 if d[0] == "3" else -1)
`;

const HIDDEN_TESTS = [
  { input: "5\n1 2 3 4 5\n", expectedOutput: "1" },
  { input: "1\n7\n", expectedOutput: "7" },
  { input: "4\n10 10 10 10\n", expectedOutput: "0" },
  { input: "3\n1 1 100\n", expectedOutput: "98" },
];

test("custom contest: create, upload HTML, correct, add hidden tests, solve, verify secrecy", async ({ page }) => {
  await signup(page, "E2E Contest", uniqueEmail("contest"));

  // 1-2. Create a university contest.
  await page.goto("/contests/new");
  const contestName = `E2E Cup ${Date.now()}`;
  await page.getByLabel("Contest name").fill(contestName);
  await page.getByLabel("University").fill("Test University");
  await page.getByLabel("Year").fill("2025");
  await page.getByRole("button", { name: "Create contest" }).click();
  await expect(page.getByRole("heading", { name: contestName })).toBeVisible();

  // 3. Upload an HTML problem.
  await page.getByRole("link", { name: "Import HTML" }).click();
  await page.getByLabel("Choose files").setInputFiles({
    name: "problem-c.html",
    mimeType: "text/html",
    buffer: readFileSync("tests/fixtures/university-style.html"),
  });
  await page.getByRole("button", { name: "Extract problems" }).click();

  // 4. Parsed statement is shown.
  await expect(page.getByRole("heading", { name: /Balanced Teams/ }).first()).toBeVisible();
  const title = page.getByLabel("Title", { exact: true });
  await expect(title).toHaveValue("Balanced Teams");
  await expect(page.getByLabel("Time limit (ms)")).toHaveValue("2000");

  // 5. Correct extracted content.
  await title.fill("Balanced Teams (corrected)");
  await page.getByLabel("Problem statement").fill(
    "There are *n* students with skill levels. Split them into two teams whose total skills differ as little as possible. Print the minimum difference.",
  );

  // 6-8. Save (examples become visible sample tests).
  await page.getByRole("button", { name: "Save problem" }).click();
  await expect(page.getByText(/Saved “Balanced Teams \(corrected\)”/)).toBeVisible();
  await page.getByRole("link", { name: "Manage tests" }).click();
  await expect(page.getByText("Samples · 2")).toBeVisible();
  await expect(page.getByText("This problem has no hidden tests")).toBeVisible();

  // 7. Add hidden tests via JSON import.
  await page.locator('input[type="file"][accept*=".json"]').setInputFiles({
    name: "tests.json",
    mimeType: "application/json",
    buffer: Buffer.from(JSON.stringify(HIDDEN_TESTS)),
  });
  await expect(page.getByText("Imported 4 test(s).")).toBeVisible();
  await expect(page.getByText("Hidden · 4")).toBeVisible();

  // 9. Open the workspace.
  await page.getByRole("link", { name: "Start solving" }).click();
  await expect(page.getByRole("heading", { name: "Balanced Teams (corrected)" })).toBeVisible();
  await expect(page.getByText("4 hidden tests run on Submit")).toBeVisible();
  const problemUrl = page.url();
  const slug = problemUrl.split("/problems/")[1];

  // A sample-passing hack must be rejected by the hidden tests (13-14: correct verdict, secrecy).
  await chooseLanguage(page, "Python 3");
  await setCode(page, SAMPLE_HACK);
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByText("Tests passed", { exact: true })).toBeVisible({ timeout: 60_000 });
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByText("Wrong Answer").first()).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText(/Failed on hidden test \d of 6/)).toBeVisible();
  await expect(page.getByText("Hidden test data is not shown.").first()).toBeAttached();

  // 10-13. Correct solution: run samples, submit against all tests.
  await setCode(page, SOLUTION);
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByText("2 / 2 tests passed")).toBeVisible({ timeout: 60_000 });
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByText("6 / 6 tests passed")).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText(/^Accepted$/).first()).toBeVisible();

  // 14. Hidden tests never reach the client: public problem API, submission API and page HTML.
  const problem = await (await page.request.get(`/api/problems/${slug}`)).json();
  expect(problem.problem.sampleTestCases).toHaveLength(2);
  expect(problem.problem.hiddenTestCount).toBe(4);
  const list = await (await page.request.get(`/api/submissions?problemId=${slug}`)).json();
  for (const s of list.submissions.filter((x: { kind: string }) => x.kind === "SUBMIT")) {
    const detail = (await (await page.request.get(`/api/submissions/${s.id}`)).json()).submission;
    for (const r of detail.results.filter((x: { isSample: boolean }) => !x.isSample)) {
      expect(Object.keys(r).sort()).toEqual(["index", "isSample", "memoryKb", "status", "timeMs"]);
    }
  }
  const html = await (await page.request.get(problemUrl)).text();
  expect(html).not.toContain("10 10 10 10");
  expect(html).not.toContain("1 1 100");

  // 15. Submission history.
  await page.getByRole("tab", { name: "Submissions" }).click();
  await expect(page.getByText("Wrong Answer").first()).toBeVisible();
  await expect(page.getByText("Accepted").first()).toBeVisible();

  // 16. Solved status persists.
  await page.reload();
  await expect(page.locator("article").getByText("Accepted")).toBeVisible();
  await page.goto("/contests?mine=true");
  await expect(page.getByText("1 solved")).toBeVisible();
});

test("another user cannot see a private imported problem", async ({ browser }) => {
  const owner = await browser.newPage();
  await signup(owner, "Owner", uniqueEmail("owner"));
  const res = await owner.request.post("/api/problems", {
    data: {
      title: "Private Secret Problem",
      statement: "secret",
      testCases: [{ input: "1\n", expectedOutput: "1", isSample: false }],
    },
  });
  expect(res.status()).toBe(201);
  const { problem } = await res.json();

  const other = await browser.newPage();
  await signup(other, "Other", uniqueEmail("other"));
  expect((await other.request.get(`/api/problems/${problem.slug}`)).status()).toBe(404);
  expect((await other.request.get(`/api/problems/${problem.slug}/testcases`)).status()).toBe(404);
  expect((await other.request.patch(`/api/problems/${problem.slug}`, { data: { title: "hacked" } })).status()).toBe(404);
  const search = await (await other.request.get("/api/search?q=Private%20Secret")).json();
  expect(search.problems).toHaveLength(0);
  // Making it public without confirming redistribution rights is refused.
  const pub = await owner.request.patch(`/api/problems/${problem.slug}`, { data: { visibility: "PUBLIC" } });
  expect(pub.status()).toBe(400);
});
