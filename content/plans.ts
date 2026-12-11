/**
 * Study plans (ordered, sectioned collections). Lists such as Blind 75 and
 * NeetCode 150 are generated from the catalog dataset in prisma/seed.ts.
 */
type PlanItem = { slug: string; section: string };

const sprint = (section: string, slugs: string[]): PlanItem[] => slugs.map((slug) => ({ slug, section }));

export const PLANS: { slug: string; name: string; description: string; items: PlanItem[] }[] = [
  {
    slug: "contest-prep-sprint",
    name: "University Contest Prep Sprint",
    description:
      "Harder judged problems covering the techniques that show up most in university programming contests: binary search on the answer, graphs and shortest paths, MST, DP and geometry.",
    items: [
      ...sprint("Searching", ["koko-eating-bananas", "median-of-two-sorted-arrays", "minimum-window-substring"]),
      ...sprint("Graphs", ["course-schedule-ii", "network-delay-time", "min-cost-to-connect-all-points", "swim-in-rising-water", "cheapest-flights-within-k-stops", "tree-diameter"]),
      ...sprint("Dynamic programming", ["longest-increasing-subsequence", "edit-distance", "burst-balloons", "unique-paths-ii"]),
      ...sprint("Backtracking & math", ["n-queens-ii", "max-points-on-a-line", "prefix-counter"]),
    ],
  },
  {
    slug: "two-week-interview-sprint",
    name: "Two-Week Interview Sprint",
    description: "Thirty core judged problems, two or three a day, one pattern at a time. A compact warm-up before interviews.",
    items: [
      ...sprint("Days 1-2: Arrays & hashing", ["two-sum", "contains-duplicate", "group-anagrams", "top-k-frequent-elements"]),
      ...sprint("Days 3-4: Pointers & windows", ["valid-palindrome", "3sum", "best-time-to-buy-and-sell-stock", "longest-substring-without-repeating-characters"]),
      ...sprint("Days 5-6: Stacks & binary search", ["valid-parentheses", "daily-temperatures", "binary-search", "search-in-rotated-sorted-array"]),
      ...sprint("Days 7-8: Linked lists & trees", ["reverse-linked-list", "merge-two-sorted-lists", "maximum-depth-of-binary-tree", "binary-tree-level-order-traversal", "validate-binary-search-tree"]),
      ...sprint("Days 9-10: Heaps & backtracking", ["kth-largest-element-in-an-array", "subsets", "combination-sum"]),
      ...sprint("Days 11-12: Graphs", ["number-of-islands", "clone-graph", "course-schedule"]),
      ...sprint("Days 13-14: DP & greedy", ["climbing-stairs", "house-robber", "coin-change", "maximum-subarray", "jump-game", "merge-intervals", "longest-common-subsequence"]),
    ],
  },
];
