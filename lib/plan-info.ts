import { PLAN_META, type PlanLevel } from "@/content/plans";

export type { PlanLevel };

export const LEVEL_TONE: Record<PlanLevel, "green" | "amber" | "rose"> = { Beginner: "green", Intermediate: "amber", Advanced: "rose" };

/** Rough minutes to solve a problem at each difficulty, used only for time estimates. */
const MINUTES = { EASY: 15, MEDIUM: 30, HARD: 60 } as const;

export function planMeta(slug: string) {
  return PLAN_META[slug] ?? null;
}

type Mix = { difficulty: "EASY" | "MEDIUM" | "HARD"; total: number }[];

export function estimateMinutes(mix: Mix, solvedMix?: Mix) {
  const sum = (m: Mix) => m.reduce((n, d) => n + d.total * MINUTES[d.difficulty], 0);
  return Math.max(0, sum(mix) - (solvedMix ? sum(solvedMix) : 0));
}

/** "~6 h", "~45 min". */
export function formatMinutes(min: number) {
  if (min < 60) return `~${Math.max(5, Math.round(min / 5) * 5)} min`;
  const h = min / 60;
  return `~${h < 10 ? Math.round(h * 2) / 2 : Math.round(h)} h`;
}
