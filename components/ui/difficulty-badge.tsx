import type { Difficulty } from "@/app/generated/prisma/enums";
import { Badge } from "@/components/ui/badge";

export const DIFFICULTY_META: Record<Difficulty, { label: string; dot: string; chip: string }> = {
  EASY: { label: "Easy", dot: "bg-easy", chip: "bg-easy/12 text-easy" },
  MEDIUM: { label: "Medium", dot: "bg-medium", chip: "bg-medium/14 text-medium" },
  HARD: { label: "Hard", dot: "bg-hard", chip: "bg-hard/12 text-hard" },
};

/** Colored pill: the label itself carries the difficulty, the dot is decoration. */
export function DifficultyBadge({ difficulty }: { difficulty: Difficulty }) {
  const meta = DIFFICULTY_META[difficulty];
  return (
    <Badge variant="plain" className={`rounded-full px-2 py-0.5 font-medium ${meta.chip}`}>
      <span className={`size-1.5 rounded-full ${meta.dot}`} aria-hidden />
      {meta.label}
    </Badge>
  );
}
