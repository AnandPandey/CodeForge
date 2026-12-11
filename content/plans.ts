/**
 * Study plans (ordered, sectioned collections). Lists such as Blind 75 and
 * NeetCode 150 are generated from the catalog dataset in prisma/seed.ts.
 */
type PlanItem = { slug: string; section: string };

const sprint = (section: string, slugs: string[]): PlanItem[] => slugs.map((slug) => ({ slug, section }));

export type PlanLevel = "Beginner" | "Intermediate" | "Advanced";

/** Presentation info shown on plan cards and pages (level, time frame, who it is for). */
export const PLAN_META: Record<string, { level: PlanLevel; duration: string; audience: string }> = {
  "beginner-30-day": { level: "Beginner", duration: "30 days", audience: "New to DSA: one problem a day, easy first." },
  "two-week-interview-sprint": { level: "Intermediate", duration: "14 days", audience: "A compact warm-up before interviews." },
  "contest-prep-sprint": { level: "Advanced", duration: "About 2 weeks", audience: "Core contest techniques in one pass." },
  "contest-training-8-week": { level: "Advanced", duration: "8 weeks", audience: "Six problems a week, ending with a mock contest." },
  "graphs-mastery": { level: "Intermediate", duration: "3 weeks", audience: "From flood fill to bridges and spanning trees." },
  "dp-mastery": { level: "Intermediate", duration: "4 weeks", audience: "Dynamic programming from 1-D basics to hard states." },
};

export const PLANS: { slug: string; name: string; description: string; items: PlanItem[] }[] = [
  {
    slug: "beginner-30-day",
    name: "Beginner 30-Day Plan",
    description:
      "One problem a day for a month. Starts with easy problems on arrays, strings and pointers, then stacks, windows, searching, lists, trees, and a first taste of graphs and DP. Mixes well-known problems with CodeForge originals.",
    items: [
      ...sprint("Week 1: Arrays & pointers", ["two-sum", "contains-duplicate", "valid-anagram", "next-twin-index", "valid-palindrome", "widest-price-band", "exclusive-sorted-values"]),
      ...sprint("Week 2: Stacks, windows & searching", ["valid-parentheses", "magnet-chain-reduction", "best-time-to-buy-and-sell-stock", "quietest-window-start", "binary-search", "sorted-band-counts", "donation-goal-day"]),
      ...sprint("Week 3: Linked lists & trees", ["reverse-linked-list", "merge-two-sorted-lists", "peak-values-list", "linked-list-cycle", "maximum-depth-of-binary-tree", "invert-binary-tree", "same-tree", "leaf-depth-weighted-sum"]),
      ...sprint("Week 4: Graphs, DP & wrap-up", ["climbing-stairs", "min-cost-climbing-stairs", "spaced-stall-openings", "circle-size-spread", "number-of-islands", "house-robber", "kth-largest-element-in-a-stream", "gentle-slope-landscaping"]),
    ],
  },
  {
    slug: "contest-training-8-week",
    name: "Contest Training: 8 Weeks",
    description:
      "Six problems a week for university-contest style practice: binary search on the answer, graphs, shortest paths, two weeks of DP, data structures, number theory and geometry, then a week of hard mixed problems like a real contest set. Built mostly from CodeForge originals.",
    items: [
      ...sprint("Week 1: Binary search on the answer", ["koko-eating-bananas", "sprinkler-min-radius", "reservoir-fill-level", "kth-beacon-flash", "kth-cross-gap", "median-of-two-sorted-arrays"]),
      ...sprint("Week 2: Graph structure", ["rotting-oranges", "trim-dead-end-roads", "largest-circle-timeline", "rhythm-route", "balanced-rival-teams", "collapsing-bridges"]),
      ...sprint("Week 3: Shortest paths & spanning trees", ["network-delay-time", "cheapest-flights-within-k-stops", "one-free-ferry", "waiting-ferries", "min-cost-to-connect-all-points", "cable-cut-rebuild-costs"]),
      ...sprint("Week 4: Dynamic programming I", ["coin-change", "longest-increasing-subsequence", "coupon-shopping-spree", "one-leap-garden-toll", "stage-show-streak-limit", "edit-distance"]),
      ...sprint("Week 5: Dynamic programming II", ["burst-balloons", "drifting-transcript-match", "ordered-depot-tour", "paired-lantern-release", "rush-hour-dish-order", "distinct-subsequences"]),
      ...sprint("Week 6: Data structures", ["sliding-window-maximum", "rolling-bottom-sums", "skyline-sightline-counts", "bracket-slice-census", "rolling-keyword-tally", "xor-pairs-at-least-threshold"]),
      ...sprint("Week 7: Math, bits & geometry", ["polygon-interior-lattice-points", "geometric-chime-sums", "strongest-shared-switches", "xor-subset-count", "exact-gcd-pair-count", "pylon-ring-placements"]),
      ...sprint("Week 8: Mock contest (hard mix)", ["cheapest-stage-lighting", "best-crew-score", "nested-difference-quadruples", "even-census-subarrays", "ring-stall-regret-picks", "critical-junction-count"]),
    ],
  },
  {
    slug: "graphs-mastery",
    name: "Graphs Mastery",
    description:
      "Everything graphs in a sensible order: grid flood fill, graph structure and ordering, a set of original graph problems, shortest paths and spanning trees, and finally the hard ones.",
    items: [
      ...sprint("Grids & flood fill", ["number-of-islands", "max-area-of-island", "rotting-oranges", "walls-and-gates", "surrounded-regions", "pacific-atlantic-water-flow"]),
      ...sprint("Graph structure & ordering", ["clone-graph", "graph-valid-tree", "number-of-connected-components-in-an-undirected-graph", "redundant-connection", "course-schedule", "course-schedule-ii"]),
      ...sprint("CodeForge originals", ["blackout-reach", "circle-size-spread", "exact-hop-guests", "trim-dead-end-roads", "rhythm-route"]),
      ...sprint("Shortest paths & spanning trees", ["network-delay-time", "cheapest-flights-within-k-stops", "min-cost-to-connect-all-points", "swim-in-rising-water"]),
      ...sprint("Hard", ["word-ladder", "alien-dictionary", "collapsing-bridges", "critical-junction-count"]),
    ],
  },
  {
    slug: "dp-mastery",
    name: "Dynamic Programming Mastery",
    description:
      "Thirty DP problems in a deliberate order: 1-D foundations, knapsack and counting, strings, grids, then advanced states. Originals and well-known problems are mixed so each idea shows up in more than one disguise.",
    items: [
      ...sprint("1-D foundations", ["climbing-stairs", "min-cost-climbing-stairs", "house-robber", "house-robber-ii", "decode-ways", "spaced-stall-openings", "steady-step-segments"]),
      ...sprint("Knapsack & counting", ["coin-change", "coin-change-ii", "partition-equal-subset-sum", "target-sum", "coupon-shopping-spree", "banner-panel-layouts"]),
      ...sprint("Strings", ["longest-common-subsequence", "edit-distance", "word-break", "palindromic-substrings", "drifting-transcript-match", "hummed-tune-stretch"]),
      ...sprint("Grids & paths", ["unique-paths", "unique-paths-ii", "longest-increasing-path-in-a-matrix", "zigzag-cable-descent", "shelf-packing-penalty"]),
      ...sprint("Advanced states", ["burst-balloons", "distinct-subsequences", "regular-expression-matching", "ordered-depot-tour", "rush-hour-dish-order", "paired-lantern-release"]),
    ],
  },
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
