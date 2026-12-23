import { expect, test } from "@playwright/test";
import { signup, uniqueEmail } from "./helpers";

test("lists: one record per problem across Blind 75 / CodeForge 150 / practice list, with real counts", async ({ page, request }) => {
  await page.goto("/plans");
  // A card is a link containing its heading (the heading is the stable part of its accessible name).
  const card = (name: string) => page.getByRole("link").filter({ has: page.getByRole("heading", { name, exact: true }) });
  await expect(card("Blind 75")).toBeVisible();
  await expect(card("CodeForge 150")).toBeVisible();
  await expect(card("Beginner 30-Day Plan")).toBeVisible();
  await card("Blind 75").click();
  await expect(page.getByRole("heading", { name: "Blind 75" })).toBeVisible();
  await expect(page.getByText(/0 of 75 solved/)).toBeVisible();
  // CodeForge 250 is not bundled: it is listed as an empty, admin-importable collection.
  await page.goto("/plans/neetcode-250");
  await expect(page.getByText("This list has no problems yet.")).toBeVisible();

  // Difficulty comes from the dataset: spot-check across list, explorer and problem page.
  await page.goto("/plans/neetcode-150?difficulty=HARD");
  await expect(page.getByRole("link", { name: "Trapping Rain Water", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Two Sum", exact: true })).toHaveCount(0);

  // The same problem is one row, regardless of how many lists contain it.
  const all = await (await request.get("/api/problems?q=Two%20Sum&pageSize=50")).json();
  expect(all.problems.filter((p: { slug: string }) => p.slug === "two-sum")).toHaveLength(1);
});

test("explorer filters by list and judging, and link-out problems explain themselves", async ({ page }) => {
  await signup(page, "Catalog", uniqueEmail("catalog"));
  await page.goto("/problems?list=blind-75&judged=true");
  await expect(page.getByRole("link", { name: "Two Sum", exact: true })).toBeVisible();
  // A catalog problem without CodeForge tests opens a reference page, not an editor.
  await page.goto("/problems/length-of-last-word");
  await expect(page.getByRole("heading", { name: "Length of Last Word" })).toBeVisible();
  await expect(page.getByText(/cannot be run or judged/)).toBeVisible();
  await expect(page.getByRole("link", { name: "Open the original problem" })).toHaveAttribute("href", /leetcode\.com\/problems\/length-of-last-word/);
  await expect(page.locator(".monaco-editor")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Submit" })).toHaveCount(0);

  // Self-reported progress: allowed here, refused for judged problems.
  await page.getByRole("button", { name: "I solved this elsewhere" }).click();
  await expect(page.getByRole("button", { name: /Marked as solved/ })).toBeVisible();
  await page.reload();
  await expect(page.getByRole("button", { name: /Marked as solved/ })).toBeVisible();
  const judged = await page.request.put("/api/problems/two-sum/self-report");
  expect(judged.status()).toBe(400);
  await page.goto("/dashboard");
  await expect(page.getByText("Solved", { exact: true }).locator("..").getByText("1", { exact: true })).toBeVisible();
});

test("judged FUNCTION problems with linked lists, trees and design classes run through the judge", async ({ page }) => {
  await signup(page, "Structures", uniqueEmail("struct"));
  const solve = async (problemId: string, language: string, code: string) => {
    const res = await page.request.post("/api/submissions", { data: { problemId, language, code, kind: "SUBMIT" } });
    expect(res.status()).toBe(201);
    return (await res.json()).submission as { status: string; passedCount: number; totalCount: number };
  };
  expect(await solve("reverse-linked-list", "PYTHON", "class Solution:\n    def reverseList(self, head):\n        prev = None\n        while head:\n            head.next, prev, head = prev, head, head.next\n        return prev\n")).toMatchObject({ status: "ACCEPTED" });
  expect(await solve("invert-binary-tree", "JAVA", "class Solution {\n    public TreeNode invertTree(TreeNode root) {\n        if (root == null) return null;\n        TreeNode l = invertTree(root.left), r = invertTree(root.right);\n        root.left = r; root.right = l;\n        return root;\n    }\n}\n")).toMatchObject({ status: "ACCEPTED" });
  expect(await solve("min-stack", "CPP", "class MinStack {\n    vector<pair<int,int>> st;\npublic:\n    MinStack() {}\n    void push(int val) { st.push_back({val, st.empty() ? val : min(val, st.back().second)}); }\n    void pop() { st.pop_back(); }\n    int top() { return st.back().first; }\n    int getMin() { return st.back().second; }\n};\n")).toMatchObject({ status: "ACCEPTED" });
  expect((await solve("min-stack", "JAVASCRIPT", "class MinStack {\n  constructor() { this.s = []; }\n  push(v) { this.s.push(v); }\n  pop() { this.s.pop(); }\n  top() { return this.s[this.s.length - 1]; }\n  getMin() { return this.s[0]; }\n}\n")).status).toBe("WRONG_ANSWER");
  // An unmodified starter template is a wrong answer, never an accidental pass.
  expect((await solve("reverse-linked-list", "PYTHON", "class Solution:\n    def reverseList(self, head):\n        return head\n")).status).toBe("WRONG_ANSWER");
});
