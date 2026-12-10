/** Pure date helpers for activity streaks (UTC days). */
/** UTC calendar day key, e.g. "2026-12-10". */
export const dayKey = (d: Date) => d.toISOString().slice(0, 10);

/** Consecutive days (UTC) with at least one submission, ending today or yesterday. */
export function computeStreak(days: Set<string>, now: Date) {
  const d = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
  if (!days.has(dayKey(d))) d.setUTCDate(d.getUTCDate() - 1);
  let streak = 0;
  while (days.has(dayKey(d))) {
    streak++;
    d.setUTCDate(d.getUTCDate() - 1);
  }
  return streak;
}

export function longestStreak(days: Set<string>) {
  const sorted = [...days].sort();
  let best = 0;
  let run = 0;
  let prev: number | null = null;
  for (const k of sorted) {
    const t = Date.parse(k + "T00:00:00Z");
    run = prev !== null && t - prev === 86_400_000 ? run + 1 : 1;
    best = Math.max(best, run);
    prev = t;
  }
  return best;
}

