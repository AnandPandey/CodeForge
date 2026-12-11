import { describe, expect, it } from "vitest";
import { checkProductionEnv } from "@/lib/env-guard";

const good = {
  JUDGE_API_TOKEN: "a-long-random-secret-value-1234",
  ADMIN_EMAILS: "me@example.com",
  DATABASE_URL: "postgresql://app:s3cret@db.example.com:5432/codeforge",
  APP_URL: "https://codeforge.example.com",
  JUDGE_URL: "https://judge.example.com",
};

describe("checkProductionEnv", () => {
  it("accepts a safe configuration", () => {
    expect(checkProductionEnv(good)).toEqual({ errors: [], warnings: [] });
  });
  it("rejects missing, default and short judge tokens", () => {
    for (const t of [undefined, "", "dev-judge-token-change-me", "short"]) {
      expect(checkProductionEnv({ ...good, JUDGE_API_TOKEN: t }).errors.join()).toMatch(/JUDGE_API_TOKEN/);
    }
  });
  it("rejects the development admin and the development database password", () => {
    expect(checkProductionEnv({ ...good, ADMIN_EMAILS: "admin@codeforge.local" }).errors.join()).toMatch(/ADMIN_EMAILS/);
    expect(checkProductionEnv({ ...good, ADMIN_EMAILS: undefined }).errors.join()).toMatch(/ADMIN_EMAILS/);
    expect(checkProductionEnv({ ...good, DATABASE_URL: "postgresql://codeforge:codeforge@x:5432/codeforge" }).errors.join()).toMatch(/DATABASE_URL/);
  });
  it("warns, without failing, about localhost URLs and partial GitHub config", () => {
    const r = checkProductionEnv({ ...good, APP_URL: "http://localhost:3000", GITHUB_CLIENT_ID: "x" });
    expect(r.errors).toEqual([]);
    expect(r.warnings.length).toBe(2);
  });
});
