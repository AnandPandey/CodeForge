import { checkProductionEnv } from "@/lib/env-guard";

/** Runs once when the server starts (not during `next build`). */
export function register() {
  if (process.env.NEXT_RUNTIME !== "nodejs") return;
  if (process.env.NODE_ENV !== "production" || process.env.NEXT_PHASE === "phase-production-build") return;

  const { errors, warnings } = checkProductionEnv(process.env);
  for (const w of warnings) console.warn(`[config] warning: ${w}`);
  if (errors.length === 0) return;

  const message = `Refusing to start with an unsafe production configuration:\n- ${errors.join("\n- ")}`;
  if (process.env.ALLOW_INSECURE_DEFAULTS === "1") {
    console.warn(`[config] ${message}\n[config] continuing because ALLOW_INSECURE_DEFAULTS=1`);
    return;
  }
  throw new Error(`${message}\n(Set ALLOW_INSECURE_DEFAULTS=1 only to test a production build locally.)`);
}
