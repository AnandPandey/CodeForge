import { expect, test } from "@playwright/test";
import { chooseLanguage, login, logout, setCode, signup, uniqueEmail } from "./helpers";

const JAVA_SOLUTION = `class Solution {
    public int[] pairSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            Integer j = seen.get(target - nums[i]);
            if (j != null) return new int[]{j, i};
            seen.put(nums[i], i);
        }
        return new int[0];
    }
}`;

test("standard problem: register, solve in Java, progress persists across logout/login", async ({ page }) => {
  const email = uniqueEmail("std");
  // 1-2. Register (which also logs in).
  await signup(page, "E2E Student", email);

  // 3-5. Roadmap -> topic -> problem.
  await page.goto("/roadmap");
  await page.getByRole("link", { name: /Arrays & Hashing/ }).first().click();
  await expect(page.getByRole("heading", { name: "Arrays & Hashing" })).toBeVisible();
  await page.getByRole("link", { name: "Pair Sum Indices" }).click();
  await expect(page.getByRole("heading", { name: "Pair Sum Indices" })).toBeVisible();

  // 6. Write a Java solution.
  await chooseLanguage(page, "Java 17");
  await setCode(page, JAVA_SOLUTION, "Java 17");

  // 7. Run sample tests.
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByText("Tests passed", { exact: true })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByText("2 / 2 tests passed")).toBeVisible();

  // 8-10. Submit -> real verdict -> solved.
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByText(/^Accepted$/).first()).toBeVisible({ timeout: 90_000 });
  await expect(page.getByText("9 / 9 tests passed")).toBeVisible();

  // 11-12. Refresh: solved state shown, draft restored from the server.
  await page.reload();
  await expect(page.locator("article").getByText("Accepted")).toBeVisible();
  await expect(page.locator(".monaco-editor").getByText("seen.put").first()).toBeVisible({ timeout: 60_000 });

  // 13-15. Log out, log back in, progress persists.
  await page.goto("/dashboard");
  await logout(page);
  await login(page, email, "/dashboard");
  await expect(page.getByText("Recently solved").locator("..").locator("..").getByText("Pair Sum Indices")).toBeVisible();
  await page.goto("/problems?status=solved");
  await expect(page.getByRole("link", { name: "Pair Sum Indices" })).toBeVisible();
});

test("wrong answers and runtime errors get real verdicts", async ({ page }) => {
  await signup(page, "E2E Verdicts", uniqueEmail("verdict"));
  await page.goto("/problems/stair-climbing-ways");
  await chooseLanguage(page, "Python 3");
  await setCode(page, "class Solution:\n    def climbWays(self, n):\n        return n\n");
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByText("Wrong Answer").first()).toBeVisible({ timeout: 60_000 });

  await setCode(page, "class Solution:\n    def climbWays(self, n):\n        return 1 // 0\n");
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByText("Runtime Error").first()).toBeVisible({ timeout: 60_000 });

  await setCode(page, "class Solution:\n    def climbWays(self, n):\n        while True: pass\n");
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByText("Time Limit Exceeded").first()).toBeVisible({ timeout: 90_000 });
});

test("guests can browse but cannot run code or read others' data", async ({ page, request }) => {
  await page.goto("/problems");
  await expect(page.getByRole("link", { name: "Pair Sum Indices" })).toBeVisible();
  await page.goto("/problems/pair-sum-indices");
  await expect(page.getByRole("link", { name: "Log in to run code" })).toBeVisible();
  const res = await request.post("/api/submissions", { data: { problemId: "pair-sum-indices", language: "PYTHON", code: "print(1)", kind: "RUN" } });
  expect(res.status()).toBe(401);
  expect((await request.get("/api/submissions")).status()).toBe(401);
  expect((await request.get("/api/problems/pair-sum-indices/testcases")).status()).toBe(401);
});
