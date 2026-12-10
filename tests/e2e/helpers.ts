import { expect, type Page } from "@playwright/test";

export const uniqueEmail = (prefix: string) => `${prefix}-${Date.now()}-${Math.floor(Math.random() * 1e6)}@example.test`;
export const PASSWORD = "e2e-test-password-123";

export async function signup(page: Page, name: string, email: string) {
  await page.goto("/signup");
  await page.getByLabel("Name").fill(name);
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL(/\/dashboard/);
}

export async function login(page: Page, email: string, next = "/dashboard") {
  await page.goto(`/login?next=${encodeURIComponent(next)}`);
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Log in" }).click();
  await expect(page).toHaveURL(new RegExp(next.replace(/[/?]/g, "\\$&")));
}

export async function logout(page: Page) {
  await page.getByRole("button", { name: "Account menu" }).click();
  await page.getByRole("menuitem", { name: "Log out" }).click();
  await expect(page.getByRole("link", { name: "Log in" }).first()).toBeVisible();
}

const LANG_IDS: Record<string, string> = { "Python 3": "PYTHON", "Java 17": "JAVA", "C++17": "CPP", JavaScript: "JAVASCRIPT" };

/**
 * Puts `code` into the editor for `language` by saving it as the user's draft
 * (PUT /api/problems/[slug]/code) and reloading the workspace, which restores
 * drafts from the server. This exercises the real autosave/restore path and
 * avoids flaky synthetic typing into Monaco.
 */
export async function setCode(page: Page, code: string, language = "Python 3") {
  const slug = new URL(page.url()).pathname.split("/problems/")[1];
  const res = await page.request.put(`/api/problems/${slug}/code`, { data: { language: LANG_IDS[language], code } });
  expect(res.ok()).toBeTruthy();
  await page.evaluate((lang) => localStorage.setItem("cf:language", lang), LANG_IDS[language]);
  await page.reload();
  await expect(page.getByLabel("Language")).toHaveValue(LANG_IDS[language]);
  const firstWord = code.trim().split(/\s+/)[0];
  await expect(page.locator(".monaco-editor .view-lines").first()).toContainText(firstWord, { timeout: 60_000 });
}

export async function chooseLanguage(page: Page, label: string) {
  await page.getByLabel("Language").selectOption({ label });
}
