/**
 * Special checkers for problems with more than one correct answer that an
 * order-insensitive comparison cannot express. Each receives the parsed input
 * lines, the reference answer and the user's answer.
 */
type Judge = (args: unknown[], expected: unknown, actual: unknown) => boolean;

const isPalindrome = (s: string) => s === [...s].reverse().join("");

export const specialJudges: Record<string, Judge> = {
  /** Any palindromic substring of maximum length. */
  "longest-palindromic-substring": ([s], expected, actual) =>
    typeof actual === "string" &&
    typeof expected === "string" &&
    actual.length === expected.length &&
    isPalindrome(actual) &&
    (s as string).includes(actual),

  /** Any ordering of the courses consistent with the prerequisites, or [] when impossible. */
  "course-schedule-ii": ([n, prereqs], expected, actual) => {
    if (!Array.isArray(actual) || !Array.isArray(expected)) return false;
    if (expected.length === 0) return actual.length === 0;
    if (actual.length !== n || new Set(actual).size !== n) return false;
    const pos = new Map<number, number>();
    actual.forEach((c, i) => pos.set(c as number, i));
    if ([...pos.keys()].some((c) => !Number.isInteger(c) || c < 0 || c >= (n as number))) return false;
    return (prereqs as [number, number][]).every(([a, b]) => pos.get(b)! < pos.get(a)!);
  },

  /**
   * Any letter order consistent with the sorted dictionary that uses each
   * letter appearing in the words exactly once; "" when no order exists.
   */
  "alien-dictionary": ([words], expected, actual) => {
    if (typeof actual !== "string" || typeof expected !== "string") return false;
    if (expected === "") return actual === "";
    const letters = new Set((words as string[]).join(""));
    if (actual.length !== letters.size || new Set(actual).size !== actual.length || [...actual].some((c) => !letters.has(c))) return false;
    const rank = new Map([...actual].map((c, i) => [c, i]));
    const ws = words as string[];
    for (let i = 0; i + 1 < ws.length; i++) {
      const a = ws[i];
      const b = ws[i + 1];
      let j = 0;
      while (j < a.length && j < b.length && a[j] === b[j]) j++;
      if (j < a.length && j < b.length) {
        if (rank.get(a[j])! > rank.get(b[j])!) return false;
      } else if (a.length > b.length) {
        return false;
      }
    }
    return true;
  },
};

export const SPECIAL_JUDGE_NAMES = Object.keys(specialJudges);
