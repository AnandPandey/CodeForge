/**
 * Production configuration checks. Pure (takes an env object) so it can be unit tested.
 * Errors stop the server from starting; warnings are logged.
 */
export const DEFAULT_JUDGE_TOKEN = "dev-judge-token-change-me";

export type EnvReport = { errors: string[]; warnings: string[] };

export function checkProductionEnv(env: Record<string, string | undefined>): EnvReport {
  const errors: string[] = [];
  const warnings: string[] = [];

  const token = env.JUDGE_API_TOKEN ?? "";
  if (!token || token === DEFAULT_JUDGE_TOKEN || token.length < 16) {
    errors.push("JUDGE_API_TOKEN must be set to a random secret of at least 16 characters (not the development default).");
  }

  const admins = (env.ADMIN_EMAILS ?? "").split(",").map((s) => s.trim().toLowerCase()).filter(Boolean);
  if (admins.length === 0 || admins.some((e) => e.endsWith("@codeforge.local"))) {
    errors.push("ADMIN_EMAILS must list your real admin email(s); the development default admin@codeforge.local is not allowed in production.");
  }

  if (/\/\/codeforge:codeforge@/.test(env.DATABASE_URL ?? "")) {
    errors.push("DATABASE_URL uses the development database password; use a strong, private credential.");
  }

  if (/localhost|127\.0\.0\.1/.test(env.APP_URL ?? "")) {
    warnings.push("APP_URL points at localhost; email links and the GitHub OAuth callback will be wrong.");
  }
  if (/localhost|127\.0\.0\.1/.test(env.JUDGE_URL ?? "")) {
    warnings.push("JUDGE_URL points at localhost; this only works if the judge runs on the same machine as the app.");
  }

  const gh = [env.GITHUB_CLIENT_ID, env.GITHUB_CLIENT_SECRET, env.GITHUB_TOKEN_ENCRYPTION_KEY].filter(Boolean).length;
  if (gh > 0 && gh < 3) {
    warnings.push("GitHub sync is partly configured: set GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET and GITHUB_TOKEN_ENCRYPTION_KEY together.");
  }

  return { errors, warnings };
}
