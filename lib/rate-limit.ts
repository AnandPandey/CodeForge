import { ApiError } from "@/lib/api";

/**
 * Fixed-window in-memory rate limiter. Good enough for a single Node process
 * (local / one container). On multi-instance serverless hosting each instance
 * keeps its own counters — see docs/SECURITY.md.
 */
const windows = new Map<string, { start: number; count: number }>();

/** Development and test runs create many accounts from one IP; production keeps the strict limits. */
const FACTOR = process.env.NODE_ENV === "production" ? 1 : Number(process.env.RATE_LIMIT_DEV_FACTOR ?? 50);

export function rateLimit(key: string, baseLimit: number, windowMs: number) {
  const limit = baseLimit * FACTOR;
  const now = Date.now();
  const w = windows.get(key);
  if (!w || now - w.start >= windowMs) {
    windows.set(key, { start: now, count: 1 });
    return;
  }
  w.count++;
  if (w.count > limit) {
    const retry = Math.ceil((w.start + windowMs - now) / 1000);
    throw new ApiError(429, "rate_limited", `Too many requests. Try again in ${retry}s.`);
  }
  if (windows.size > 10_000) {
    for (const [k, v] of windows) if (now - v.start >= windowMs) windows.delete(k);
  }
}

export function clientIp(req: Request) {
  return req.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || req.headers.get("x-real-ip") || "local";
}
