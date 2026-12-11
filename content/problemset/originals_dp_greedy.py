"""
CodeForge originals: dynamic programming and greedy.
"""
from cf import problem, fn, ints, word


def _walk(rng, n, p):
    h = [rng.randint(-5, 5)]
    for _ in range(n - 1):
        if rng.random() < p:
            h.append(h[-1] + rng.choice([-1, 1]))
        else:
            h.append(h[-1] + rng.choice([0, 2, 3, -4, 7]))
    return h


def _grid(rng, r, c, hi=1000):
    return [[rng.randint(0, hi) for _ in range(c)] for _ in range(r)]


def _before(rng, n, k):
    perm = list(range(n))
    rng.shuffle(perm)
    out = set()
    tries = 0
    while len(out) < k and tries < 1000:
        tries += 1
        i, j = sorted(rng.sample(range(n), 2))
        out.add((perm[i], perm[j]))
    return [list(p) for p in sorted(out)]


def _dist(rng, n):
    return [[0 if i == j else rng.randint(1, 1000) for j in range(n)] for i in range(n)]


PROBLEMS = [
    # ------------------------------------------------------------------ DP
    problem(
        slug="spaced-stall-openings",
        title="Spaced Stall Openings",
        difficulty="EASY",
        topics=["dynamic-programming"],
        tags=["1d-dp"],
        statement="""
You run a market stall over `n` consecutive days. `sales[i]` is the money you would earn if the stall is open on day `i`.

Setting up and packing away is exhausting, so any two days on which you open must be at least `gap` days apart (their indices differ by `gap` or more). With `gap = 1` you could open every day.

Return the largest total amount of money you can earn.
""",
        constraints="- `1 <= n <= 10^5`\n- `0 <= sales[i] <= 10^4`\n- `1 <= gap <= 10^5`",
        hints=["Let `best[i]` be the answer using only the first `i` days.", "On day `i` you either stay closed (`best[i-1]`) or open and add the best result from `gap` days earlier."],
        editorial="Define `best[i]` as the maximum total using the first `i` days. For day `i` (1-indexed), either skip it, giving `best[i-1]`, or open it, giving `sales[i-1] + best[max(0, i-gap)]`, since the previous opening must lie within the first `i-gap` days. The answer is `best[n]`. Time O(n).",
        signature=fn("maxStallEarnings", [("sales", "int[]"), ("gap", "int")], "int"),
        samples=[
            ([[4, 1, 7, 3, 5], 2], "Open on days 0, 2 and 4: 4 + 7 + 5 = 16."),
            ([[5, 9, 5], 3], "Two openings would need indices at least 3 apart, so only the best single day (9) counts."),
        ],
        hidden=lambda rng: [
            [[7], 1], [[3, 0, 4], 5], [ints(rng, 10, 0, 20), 1], [ints(rng, 12, 0, 100), 3],
            [[0] * 20, 4], [ints(rng, 100000, 0, 10000), 2], [ints(rng, 100000, 0, 10000), 37],
            [[10000] * 100000, 2], [ints(rng, 100000, 0, 10000), 1], [ints(rng, 100000, 0, 10000), 100000],
        ],
        reference='''
class Solution:
    def maxStallEarnings(self, sales: List[int], gap: int) -> int:
        n = len(sales)
        best = [0] * (n + 1)
        for i in range(1, n + 1):
            take = sales[i - 1] + best[max(0, i - gap)]
            best[i] = take if take > best[i - 1] else best[i - 1]
        return best[n]
''',
    ),
    problem(
        slug="steady-step-segments",
        title="Steady Step Segments",
        difficulty="EASY",
        topics=["dynamic-programming"],
        tags=["1d-dp", "counting"],
        statement="""
A hiker records the altitude at each checkpoint of a trail in `heights`.

Call a stretch of the trail *steady* if it covers at least two consecutive checkpoints and the altitude changes by exactly `1` (up or down) between every pair of neighbouring checkpoints inside it.

Return how many steady stretches the trail contains. Stretches at different positions count separately even if they look identical.
""",
        constraints="- `1 <= heights.length <= 5 * 10^4`\n- `-10^9 <= heights[i] <= 10^9`",
        hints=["How many steady stretches end exactly at checkpoint `i`?", "If the step into `i` is `+-1`, that number is one more than the number ending at `i-1`; otherwise it is 0."],
        editorial="Let `cur[i]` be the number of steady stretches ending at `i`. If `|h[i]-h[i-1]| == 1` then `cur[i] = cur[i-1] + 1` (extend every stretch ending at `i-1`, and add the pair itself), else `cur[i] = 0`. Sum all `cur[i]`. Time O(n), memory O(1).",
        signature=fn("countSteadyStretches", [("heights", "int[]")], "int"),
        samples=[
            ([[3, 4, 5, 4]], "All three steps are +-1: 3 stretches of length 2, 2 of length 3, 1 of length 4 gives 6."),
            ([[1, 3, 4, 9]], "Only the pair (3, 4) qualifies."),
        ],
        hidden=lambda rng: [
            [[5]], [[2, 2]], [[2, 3]], [[1, -1, 0, 1, 0, -1]], [_walk(rng, 40, 0.8)],
            [_walk(rng, 1000, 0.95)], [_walk(rng, 50000, 0.5)], [list(range(50000))],
            [[i % 2 for i in range(50000)]], [[1000000000 - i for i in range(1000)]],
        ],
        reference='''
class Solution:
    def countSteadyStretches(self, heights: List[int]) -> int:
        total = cur = 0
        for i in range(1, len(heights)):
            if abs(heights[i] - heights[i - 1]) == 1:
                cur += 1
            else:
                cur = 0
            total += cur
        return total
''',
    ),
    problem(
        slug="one-leap-garden-toll",
        title="One-Leap Garden Toll",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["2d-dp", "grid"],
        statement="""
A garden is a grid of tiles; stepping on tile `(r, c)` costs `grid[r][c]`. You start on the top-left tile and must reach the bottom-right tile, paying for every tile you land on (including the first and the last).

Normally each move goes one tile **right** or one tile **down**. You also own a single magic boot: **once** during the trip you may instead jump two tiles right or two tiles down in a single move, landing on the far tile and paying only for it (the tile you flew over costs nothing).

Return the minimum total cost.
""",
        constraints="- `1 <= rows, cols <= 300`\n- `0 <= grid[r][c] <= 1000`",
        hints=["Keep two values per tile: the best cost so far with the boot still unused, and with it already used.", "A jump into tile `(r, c)` comes from `(r-2, c)` or `(r, c-2)` and must start from the unused state."],
        editorial="Let `a[r][c]` be the cheapest cost to reach `(r, c)` without using the boot and `b[r][c]` with the boot already used. `a` follows the usual right/down recurrence. `b[r][c] = grid[r][c] + min(b from above/left, a from two above, a from two left)`. The answer is `min(a, b)` at the last tile. Time O(rows*cols).",
        signature=fn("minGardenToll", [("grid", "int[][]")], "int"),
        samples=[
            ([[[1, 9, 1]]], "Jump from the first tile straight to the last: 1 + 1 = 2."),
            ([[[1, 2], [9, 1]]], "No jump is possible in a 2x2 grid; right then down costs 1 + 2 + 1 = 4."),
        ],
        hidden=lambda rng: [
            [[[7]]], [[[3, 8]]], [[[3, 8, 1]]], [[[1], [100], [1]]], [_grid(rng, 4, 4, 9)], [_grid(rng, 6, 9, 20)],
            [_grid(rng, 100, 100)], [_grid(rng, 300, 300)], [_grid(rng, 1, 300)], [_grid(rng, 300, 1)], [[[0] * 300 for _ in range(300)]],
        ],
        reference='''
class Solution:
    def minGardenToll(self, grid: List[List[int]]) -> int:
        R, C = len(grid), len(grid[0])
        INF = 10 ** 18
        a = [[INF] * C for _ in range(R)]
        b = [[INF] * C for _ in range(R)]
        for r in range(R):
            for c in range(C):
                v = grid[r][c]
                if r == 0 and c == 0:
                    a[r][c] = v
                    continue
                x = INF
                y = INF
                if r > 0:
                    x = min(x, a[r - 1][c])
                    y = min(y, b[r - 1][c])
                if c > 0:
                    x = min(x, a[r][c - 1])
                    y = min(y, b[r][c - 1])
                if r > 1:
                    y = min(y, a[r - 2][c])
                if c > 1:
                    y = min(y, a[r][c - 2])
                a[r][c] = x + v if x < INF else INF
                b[r][c] = y + v if y < INF else INF
        return min(a[R - 1][C - 1], b[R - 1][C - 1])
''',
    ),
    problem(
        slug="coupon-shopping-spree",
        title="Coupon Shopping Spree",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["knapsack"],
        statement="""
A shop sells `n` items. Item `i` costs `prices[i]` and gives you `values[i]` joy points; each item can be bought at most once.

You have `budget` coins and `coupons` half-price coupons. A coupon can be applied to one item you buy, reducing its price to `floor(price / 2)`. Each coupon is used on a different item (at most one coupon per item), and you do not have to use all of them.

Return the maximum total joy you can buy.
""",
        constraints="- `1 <= n <= 80`\n- `1 <= prices[i] <= 200`, `1 <= values[i] <= 100`\n- `0 <= budget <= 1500`\n- `0 <= coupons <= 5`",
        hints=["This is a 0/1 knapsack with an extra dimension.", "State: `dp[c][b]` = best joy using at most `c` coupons and at most `b` coins."],
        editorial="Classic knapsack with a coupon dimension. Process items one at a time; for `c` descending and `b` descending update `dp[c][b] = max(dp[c][b], dp[c][b-p]+v, dp[c-1][b-p//2]+v)`. Descending order keeps each item used once. Answer `dp[coupons][budget]`. Time O(n * coupons * budget).",
        signature=fn("maxJoy", [("prices", "int[]"), ("values", "int[]"), ("budget", "int"), ("coupons", "int")], "int"),
        samples=[
            ([[4, 6, 5], [5, 8, 6], 10, 1], "Buy items 2 and 3 using the coupon on item 2: 3 + 5 = 8 coins for 14 joy."),
            ([[3], [9], 1, 1], "The coupon halves 3 to 1 coin, which is just affordable."),
        ],
        hidden=lambda rng: [
            [[5], [7], 4, 0], [[5], [7], 0, 3], [ints(rng, 6, 1, 20), ints(rng, 6, 1, 20), 25, 2],
            [ints(rng, 10, 1, 50), ints(rng, 10, 1, 100), 60, 5], [ints(rng, 8, 1, 10), ints(rng, 8, 1, 10), 1500, 5],
            [ints(rng, 40, 1, 200), ints(rng, 40, 1, 100), 700, 3], [ints(rng, 80, 1, 200), ints(rng, 80, 1, 100), 1500, 5],
            [ints(rng, 80, 100, 200), ints(rng, 80, 1, 100), 1500, 5], [ints(rng, 80, 1, 200), [100] * 80, 1000, 0],
        ],
        reference='''
class Solution:
    def maxJoy(self, prices: List[int], values: List[int], budget: int, coupons: int) -> int:
        B, C = budget, coupons
        dp = [[0] * (B + 1) for _ in range(C + 1)]
        for p, v in zip(prices, values):
            h = p // 2
            for c in range(C, -1, -1):
                cur = dp[c]
                prev = dp[c - 1] if c else None
                for b in range(B, -1, -1):
                    best = cur[b]
                    if b >= p:
                        t = cur[b - p] + v
                        if t > best:
                            best = t
                    if c and b >= h:
                        t = prev[b - h] + v
                        if t > best:
                            best = t
                    cur[b] = best
        return dp[C][B]
''',
        time_limit_ms=6000,
    ),
    problem(
        slug="hummed-tune-stretch",
        title="Hummed Tune Stretch",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["string-dp"],
        statement="""
A song is stored as a string `song` of notes (lowercase letters). Someone hums a tune `hum`, also a string of notes.

You want the longest **contiguous** piece of `hum` whose notes all appear in `song` in the same order, though not necessarily next to each other in the song (i.e. the piece is a subsequence of `song`).

Return the length of that piece, or `0` if no single note of the hum appears in the song.
""",
        constraints="- `1 <= song.length, hum.length <= 1000`\n- Both strings consist of lowercase English letters.",
        hints=["Let `f[i][j]` be the longest piece of `hum` ending at position `j` that is a subsequence of the first `i` notes of `song`.", "If `song[i] == hum[j]`, you can extend what ended at `j-1` using the first `i-1` notes."],
        editorial="Define `f[i][j]` as above. Then `f[i][j] = f[i-1][j]`, and when `song[i-1] == hum[j-1]` also `f[i][j] = max(f[i][j], f[i-1][j-1] + 1)`: matching the last note of the piece to the current song note is always optimal. Iterating `j` downward lets one 1-D array serve as the previous row. Answer is the maximum over all cells. Time O(n*m).",
        signature=fn("longestHummedStretch", [("song", "string"), ("hum", "string")], "int"),
        samples=[
            (["abcde", "xaczd"], "\"ac\" is contiguous in the hum and a subsequence of the song; nothing longer works."),
            (["ab", "ba"], "Each single note works but \"ba\" is not a subsequence of \"ab\"."),
        ],
        hidden=lambda rng: [
            ["a", "b"], ["a", "a"], ["abc", "abc"], ["abcabc", "cba"], [word(rng, 15, "ab"), word(rng, 12, "ab")],
            [word(rng, 60, "abc"), word(rng, 50, "abc")], [word(rng, 1000, "ab"), word(rng, 1000, "ab")],
            [word(rng, 1000), word(rng, 1000)], ["ab" * 500, "ba" * 500], ["z" * 1000, "z" * 1000], [word(rng, 1000, "abcd"), "abcd" * 250],
        ],
        reference='''
class Solution:
    def longestHummedStretch(self, song: str, hum: str) -> int:
        m = len(hum)
        f = [0] * (m + 1)
        for ch in song:
            for j in range(m - 1, -1, -1):
                if hum[j] == ch:
                    v = f[j] + 1
                    if v > f[j + 1]:
                        f[j + 1] = v
        return max(f)
''',
    ),
    problem(
        slug="shelf-packing-penalty",
        title="Shelf Packing Penalty",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["partition-dp"],
        statement="""
A warehouse must put `n` crates onto shelves. The crates come in a fixed order (`weights[0]`, `weights[1]`, ...) and cannot be reordered. You must use exactly `shelves` shelves, and every shelf holds a non-empty block of consecutive crates.

A shelf holding crates with maximum weight `hi`, minimum weight `lo` and `cnt` crates has penalty `(hi - lo) * cnt`.

Return the minimum possible total penalty over all ways to split the crates into `shelves` consecutive blocks.
""",
        constraints="- `1 <= shelves <= n <= 150`\n- `1 <= weights[i] <= 1000`",
        hints=["Precompute the penalty of every block `[i, j]`.", "`dp[s][j]` = best penalty putting the first `j` crates on exactly `s` shelves."],
        editorial="Precompute `cost[i][j]` for each block in O(n^2) by extending the block while tracking min and max. Then `dp[s][j] = min over i of dp[s-1][i] + cost[i][j-1]`, with `i` ranging from `s-1` to `j-1`. Answer `dp[shelves][n]`. Time O(shelves * n^2).",
        signature=fn("minShelfPenalty", [("weights", "int[]"), ("shelves", "int")], "int"),
        samples=[
            ([[5, 1, 6, 2], 2], "Splitting as [5] | [1, 6, 2] costs 0 + 5*3 = 15; the other splits cost 16 and 15."),
            ([[3, 9], 1], "One shelf: (9-3)*2 = 12."),
        ],
        hidden=lambda rng: [
            [[4], 1], [[4, 8], 2], [[4, 8, 1, 7], 1], [ints(rng, 9, 1, 50), 3], [ints(rng, 12, 1, 1000), 5],
            [ints(rng, 150, 1, 1000), 1], [ints(rng, 150, 1, 1000), 2], [ints(rng, 150, 1, 1000), 75],
            [ints(rng, 150, 1, 1000), 149], [ints(rng, 150, 1, 1000), 150], [ints(rng, 150, 1, 1000), 40],
        ],
        reference='''
class Solution:
    def minShelfPenalty(self, weights: List[int], shelves: int) -> int:
        n = len(weights)
        cost = [[0] * n for _ in range(n)]
        for i in range(n):
            lo = hi = weights[i]
            for j in range(i, n):
                w = weights[j]
                if w < lo:
                    lo = w
                if w > hi:
                    hi = w
                cost[i][j] = (hi - lo) * (j - i + 1)
        INF = 10 ** 18
        prev = [INF] * (n + 1)
        for j in range(1, n + 1):
            prev[j] = cost[0][j - 1]
        for s in range(2, shelves + 1):
            cur = [INF] * (n + 1)
            for j in range(s, n + 1):
                best = INF
                for i in range(s - 1, j):
                    t = prev[i] + cost[i][j - 1]
                    if t < best:
                        best = t
                cur[j] = best
            prev = cur
        return prev[n]
''',
    ),
    problem(
        slug="banner-panel-layouts",
        title="Banner Panel Layouts",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["counting", "prefix-sums"],
        statement="""
A festival banner is exactly `length` units long and is built from `panels` panels placed left to right. Every panel has a whole-number width between `1` and `maxPanel` units, and the widths add up to exactly `length`.

Two layouts are different if the sequence of panel widths differs. Return the number of different layouts modulo `1_000_000_007`.
""",
        constraints="- `1 <= panels <= length <= 800`\n- `1 <= maxPanel <= 800`",
        hints=["Let `ways[k][s]` be the number of ways to make width `s` using `k` panels.", "`ways[k][s]` is a sum of a window of `maxPanel` consecutive values from row `k-1`: use prefix sums."],
        editorial="`ways[k][s] = sum of ways[k-1][s-x] for x in 1..maxPanel`. Each row is a sliding-window sum of the previous one, computable with prefix sums, so the whole table costs O(panels * length) time and O(length) memory. Reduce modulo 10^9+7 as you go.",
        signature=fn("countBannerLayouts", [("length", "int"), ("panels", "int"), ("maxPanel", "int")], "int"),
        samples=[
            ([6, 3, 3], "Width multisets {1,2,3} (6 orders) and {2,2,2} (1 order) give 7 layouts."),
            ([4, 5, 2], "Five panels need at least 5 units, but the banner is only 4 long."),
        ],
        hidden=lambda rng: [
            [1, 1, 1], [5, 1, 5], [5, 1, 4], [10, 3, 10], [12, 4, 3], [800, 800, 1], [800, 1, 800], [800, 1, 799],
            [800, 400, 2], [800, 300, 5], [800, 100, 20], [800, 500, 1], [800, 40, 800],
        ],
        reference='''
class Solution:
    def countBannerLayouts(self, length: int, panels: int, maxPanel: int) -> int:
        MOD = 10 ** 9 + 7
        n, L = length, maxPanel
        f = [0] * (n + 1)
        f[0] = 1
        for _ in range(panels):
            pre = list(accumulate(f))
            g = [0] * (n + 1)
            for s in range(1, n + 1):
                lo = s - L - 1
                g[s] = (pre[s - 1] - (pre[lo] if lo >= 0 else 0)) % MOD
            f = g
        return f[n] % MOD
''',
    ),
    problem(
        slug="paired-lantern-release",
        title="Paired Lantern Release",
        difficulty="HARD",
        topics=["dynamic-programming"],
        tags=["interval-dp"],
        statement="""
Lanterns hang in a row; `colors[i]` is the colour (a lowercase letter) of the lantern at position `i`.

In one move you may release two lanterns of the **same colour** at positions `i < j`, provided every lantern strictly between them has already been released. You score `j - i` points (the distance between their original positions). Released lanterns are gone, but positions never shift.

You may make as many moves as you like, in any order, and some lanterns may stay hanging. Return the maximum total score.
""",
        constraints="- `1 <= colors.length <= 200`\n- `colors` consists of lowercase English letters.",
        hints=["A pair can only be released once the whole gap between them has been released, so think about segments that get fully cleared.", "Let `g[i][j]` be the best score for completely clearing `colors[i..j)` (or impossible). The first lantern of the segment pairs with some later lantern of equal colour."],
        editorial="Let `g[i][j]` be the maximum score for clearing the half-open segment `[i, j)` completely, `-inf` if impossible, and `g[i][i] = 0`. Lantern `i` must pair with some `k` of the same colour with `[i+1, k)` fully cleared and the rest `[k+1, j)` cleared independently: `g[i][j] = max(g[i+1][k] + (k-i) + g[k+1][j])`. Finally a prefix DP chooses disjoint fully-cleared segments: `best[p] = max(best[p-1], max over i of best[i] + g[i][p])`. Time O(n^3) in the worst case, which is fine for n = 200.",
        signature=fn("maxLanternScore", [("colors", "string")], "int"),
        samples=[
            (["abba"], "Release the two b's first (score 1), then the a's (score 3): total 4."),
            (["abab"], "Each pair of equal colours has a different lantern between them that can never be released first."),
        ],
        hidden=lambda rng: [
            ["a"], ["aa"], ["abc"], ["aaaa"], ["abcabc"], [word(rng, 12, "ab")], [word(rng, 14, "abc")],
            [word(rng, 60, "ab")], [word(rng, 120, "abc")], ["a" * 200], [word(rng, 200, "ab")], [word(rng, 200, "abcd")],
            ["ab" * 100],
        ],
        reference='''
class Solution:
    def maxLanternScore(self, colors: str) -> int:
        s = colors
        n = len(s)
        NEG = -1
        g = [[NEG] * (n + 1) for _ in range(n + 2)]
        for i in range(n + 1):
            g[i][i] = 0
        for length in range(2, n + 1, 2):
            for i in range(0, n - length + 1):
                j = i + length
                best = NEG
                gi = g[i + 1]
                ch = s[i]
                for k in range(i + 1, j, 2):
                    if s[k] == ch:
                        a = gi[k]
                        if a < 0:
                            continue
                        b = g[k + 1][j]
                        if b < 0:
                            continue
                        t = a + (k - i) + b
                        if t > best:
                            best = t
                g[i][j] = best
        top = [0] * (n + 1)
        for p in range(1, n + 1):
            b = top[p - 1]
            for i in range(p - 2, -1, -2):
                v = g[i][p]
                if v >= 0 and top[i] + v > b:
                    b = top[i] + v
            top[p] = b
        return top[n]
''',
    ),
    problem(
        slug="ordered-depot-tour",
        title="Ordered Depot Tour",
        difficulty="HARD",
        topics=["dynamic-programming"],
        tags=["bitmask-dp"],
        statement="""
A delivery drone must visit all `n` depots exactly once. It may start at any depot and finish anywhere. Flying from depot `i` directly to depot `j` costs `dist[i][j]` (costs need not be symmetric).

Some depots must be visited before others: each pair `[a, b]` in `before` means depot `a` has to be visited earlier in the tour than depot `b`.

Return the minimum total flight cost of a valid tour, or `-1` if no tour satisfies all the constraints.
""",
        constraints="- `1 <= n <= 13`\n- `dist` is an `n x n` matrix with `dist[i][i] = 0` and `1 <= dist[i][j] <= 1000` for `i != j`\n- `0 <= before.length <= n * (n - 1) / 2`, each pair has `a != b`",
        hints=["With n this small, track the set of visited depots as a bitmask.", "State: `(visited set, current depot)`. A depot may be added only when all of its required predecessors are already in the set."],
        editorial="Let `pre[v]` be a bitmask of depots that must come before `v`. `dp[mask][last]` is the cheapest cost to have visited exactly `mask` ending at `last`. Initialise single-depot masks (that have no predecessors) with 0 and transition to every `v` not in `mask` with `pre[v] subset of mask`. The answer is the minimum over `dp[full][*]`, or -1 if none is reachable. Time O(2^n * n^2).",
        signature=fn("minOrderedTour", [("dist", "int[][]"), ("before", "int[][]")], "int"),
        samples=[
            ([[[0, 2, 9], [2, 0, 3], [9, 3, 0]], []], "Visiting 0, 1, 2 costs 2 + 3 = 5."),
            ([[[0, 2, 9], [2, 0, 3], [9, 3, 0]], [[2, 0], [0, 1]]], "Depot 2 must precede 0, which must precede 1: tour 2, 0, 1 costs 9 + 2 = 11."),
        ],
        hidden=lambda rng: [
            [[[0]], []], [[[0, 5], [3, 0]], []], [[[0, 5], [3, 0]], [[0, 1]]], [[[0, 5], [3, 0]], [[0, 1], [1, 0]]],
            [_dist(rng, 5), _before(rng, 5, 3)], [_dist(rng, 7), []], [_dist(rng, 8), _before(rng, 8, 6)],
            [_dist(rng, 13), []], [_dist(rng, 13), _before(rng, 13, 6)], [_dist(rng, 13), _before(rng, 13, 20)],
            [_dist(rng, 12), [[i, i + 1] for i in range(11)]], [_dist(rng, 12), [[0, 5], [5, 9], [9, 0]]],
        ],
        reference='''
class Solution:
    def minOrderedTour(self, dist: List[List[int]], before: List[List[int]]) -> int:
        n = len(dist)
        pre = [0] * n
        for a, b in before:
            pre[b] |= 1 << a
        INF = 10 ** 18
        full = (1 << n) - 1
        dp = [[INF] * n for _ in range(1 << n)]
        for v in range(n):
            if pre[v] == 0:
                dp[1 << v][v] = 0
        for mask in range(1, full + 1):
            row = dp[mask]
            for last in range(n):
                cur = row[last]
                if cur >= INF:
                    continue
                d = dist[last]
                for v in range(n):
                    bit = 1 << v
                    if mask & bit or (pre[v] & mask) != pre[v]:
                        continue
                    t = cur + d[v]
                    nxt = dp[mask | bit]
                    if t < nxt[v]:
                        nxt[v] = t
        ans = min(dp[full])
        return -1 if ans >= INF else ans
''',
        time_limit_ms=6000,
    ),
    # -------------------------------------------------------------- Greedy
    problem(
        slug="ordered-laundry-trips",
        title="Ordered Laundry Trips",
        difficulty="EASY",
        topics=["greedy"],
        tags=["greedy"],
        statement="""
A laundry cart must carry bundles to the dryer in the order they were collected: `weights[0]`, `weights[1]`, and so on. On each trip the cart takes a block of consecutive bundles whose total weight is at most `capacity`, and bundles can never be skipped or reordered.

Return the minimum number of trips needed to carry everything, or `-1` if some single bundle is heavier than `capacity`.
""",
        constraints="- `1 <= weights.length <= 10^5`\n- `1 <= weights[i] <= 10^4`\n- `1 <= capacity <= 10^6`",
        hints=["Because the order is fixed, each trip is a block of consecutive bundles.", "Always load as many bundles as fit before starting the next trip."],
        editorial="Sweep left to right keeping the load of the current trip. If the next bundle does not fit, start a new trip. Taking the longest possible block each time is optimal by an exchange argument: any other plan's first block can be extended to ours without breaking later blocks. A bundle heavier than the capacity makes the task impossible. Time O(n).",
        signature=fn("minLaundryTrips", [("weights", "int[]"), ("capacity", "int")], "int"),
        samples=[
            ([[4, 3, 5, 2, 6], 8], "Trips: [4,3], [5,2], [6] -> 3."),
            ([[9, 1], 5], "The first bundle weighs more than the cart can hold."),
        ],
        hidden=lambda rng: [
            [[5], 5], [[5], 4], [[1, 1, 1, 1], 4], [[2, 2, 2, 2], 3], [ints(rng, 30, 1, 20), 25],
            [ints(rng, 100000, 1, 10000), 10000], [ints(rng, 100000, 1, 10000), 1000000], [ints(rng, 100000, 1, 100), 101],
            [[10000] * 100000, 10000], [ints(rng, 1000, 1, 5000) + [10000], 9999],
        ],
        reference='''
class Solution:
    def minLaundryTrips(self, weights: List[int], capacity: int) -> int:
        trips = 1
        load = 0
        for w in weights:
            if w > capacity:
                return -1
            if load + w > capacity:
                trips += 1
                load = w
            else:
                load += w
        return trips
''',
    ),
    problem(
        slug="mixed-fruit-pairs",
        title="Mixed Fruit Pairs",
        difficulty="EASY",
        topics=["greedy"],
        tags=["greedy", "counting"],
        statement="""
A fruit seller has `counts[i]` fruits of type `i`. A gift pair consists of **two fruits of different types**, and each fruit can be placed in at most one pair.

Return the maximum number of gift pairs that can be made.
""",
        constraints="- `1 <= counts.length <= 10^5`\n- `0 <= counts[i] <= 10^4`",
        hints=["At most half of all fruits can be paired.", "The most common type can only be paired with fruits of other types."],
        editorial="Let `total` be the sum and `mx` the largest count. Two limits hold: pairs <= total // 2, and pairs <= total - mx (each pair holds at most one fruit of the most common type, so every pair consumes at least one other fruit). Both are achievable by repeatedly pairing the two currently most abundant types, so the answer is `min(total // 2, total - mx)`. Time O(n).",
        signature=fn("maxMixedPairs", [("counts", "int[]")], "int"),
        samples=[
            ([[3, 3, 1]], "Pair type 0 with type 1 three times: 3 pairs; the single type-2 fruit is left over."),
            ([[5, 1]], "Only one fruit is not of the big type, so only 1 pair."),
        ],
        hidden=lambda rng: [
            [[0]], [[4]], [[1, 1]], [[2, 2, 2]], [[10, 1, 1, 1]], [ints(rng, 20, 0, 10)], [ints(rng, 1000, 0, 100)],
            [ints(rng, 100000, 0, 10000)], [[10000] * 100000], [[10000] + [1] * 5000], [[0] * 100000],
        ],
        reference='''
class Solution:
    def maxMixedPairs(self, counts: List[int]) -> int:
        total = sum(counts)
        return min(total // 2, total - max(counts))
''',
    ),
    problem(
        slug="tasting-panel-trios",
        title="Tasting Panel Trios",
        difficulty="MEDIUM",
        topics=["greedy"],
        tags=["greedy", "binary-search-on-answer"],
        statement="""
A bakery has `counts[i]` cookies of flavour `i`. A tasting panel is a plate of exactly **three cookies of three different flavours**, and every cookie can go on at most one plate.

Return the maximum number of plates the bakery can prepare.
""",
        constraints="- `1 <= counts.length <= 10^5`\n- `0 <= counts[i] <= 10^4`",
        hints=["If `P` plates are possible, then `P - 1` plates are too.", "A flavour can appear on at most one cookie per plate, so it can contribute at most `min(counts[i], P)` cookies to `P` plates."],
        editorial="`P` plates are feasible iff `sum(min(counts[i], P)) >= 3P`. Necessity is clear; sufficiency follows from always filling a plate with the three flavours that have the most cookies left (the greedy exchange argument). Feasibility is monotone in `P`, so binary search `P` in `[0, total // 3]`. Time O(n log total).",
        signature=fn("maxTastingPlates", [("counts", "int[]")], "int"),
        samples=[
            ([[2, 2, 2, 1]], "Two plates are possible (e.g. flavours 0,1,2 twice); a third would need 9 cookies of which at most 7 are usable."),
            ([[5, 1, 1]], "Flavours 1 and 2 have a single cookie each, so only one plate."),
        ],
        hidden=lambda rng: [
            [[1]], [[1, 1]], [[1, 1, 1]], [[3, 3, 3]], [[9, 1, 1, 1]], [ints(rng, 10, 0, 6)], [ints(rng, 500, 0, 50)],
            [ints(rng, 100000, 0, 10000)], [[10000] * 100000], [[10000, 10000, 10000]], [[10000] * 3 + [1] * 99997], [[0] * 5],
        ],
        reference='''
class Solution:
    def maxTastingPlates(self, counts: List[int]) -> int:
        lo, hi = 0, sum(counts) // 3
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if sum(c if c < mid else mid for c in counts) >= 3 * mid:
                lo = mid
            else:
                hi = mid - 1
        return lo
''',
    ),
    problem(
        slug="smallest-no-twin-shuffle",
        title="Smallest No-Twin Shuffle",
        difficulty="MEDIUM",
        topics=["greedy"],
        tags=["greedy", "string", "lexicographic"],
        statement="""
Rearrange the letters of `s` (use every letter exactly once) so that no two equal letters are next to each other.

Among all such arrangements, return the lexicographically smallest one. If no valid arrangement exists, return the empty string.
""",
        constraints="- `1 <= s.length <= 3000`\n- `s` consists of lowercase English letters.",
        hints=["Build the answer left to right, always trying the smallest letter first.", "After placing a letter, check whether the remaining multiset can still be arranged with no twins and without starting with that letter."],
        editorial="Greedy with a feasibility test. Suppose `m` letters remain after placing letter `c`. The remainder can be arranged without adjacent twins and not starting with `c` iff every letter `x != c` has count <= `(m+1)//2` and `c` itself has count <= `m//2`. At every position try letters in alphabetical order (skipping the previous letter) and take the first one passing the test. If the initial string already fails (max count > `(n+1)//2`), return `\"\"`. Time O(26 * 26 * n).",
        signature=fn("smallestNoTwinShuffle", [("s", "string")], "string"),
        samples=[
            (["aabb"], "\"abab\" is the smallest arrangement without equal neighbours."),
            (["aaab"], "Three a's cannot be separated by a single b: the answer is the empty string."),
            (["aab"], "Only \"aba\" works."),
        ],
        hidden=lambda rng: [
            ["a"], ["aa"], ["ab"], ["bbbaa"], ["zzzyyyxxx"], [word(rng, 15, "abc")], [word(rng, 200, "abcdef")],
            [word(rng, 3000)], ["a" * 1500 + "b" * 1500], ["a" * 1501 + "b" * 1499], ["a" * 1500 + word(rng, 1500, "bcd")], [word(rng, 3000, "ab")],
        ],
        reference='''
class Solution:
    def smallestNoTwinShuffle(self, s: str) -> str:
        n = len(s)
        cnt = [0] * 26
        for ch in s:
            cnt[ord(ch) - 97] += 1
        if max(cnt) > (n + 1) // 2:
            return ""
        out = []
        prev = -1
        for pos in range(n):
            m = n - pos - 1
            for c in range(26):
                if cnt[c] == 0 or c == prev:
                    continue
                cnt[c] -= 1
                ok = True
                for x in range(26):
                    lim = m // 2 if x == c else (m + 1) // 2
                    if cnt[x] > lim:
                        ok = False
                        break
                if ok:
                    out.append(chr(97 + c))
                    prev = c
                    break
                cnt[c] += 1
            else:
                return ""
        return "".join(out)
''',
    ),
    problem(
        slug="ring-stall-regret-picks",
        title="Ring Stall Regret Picks",
        difficulty="HARD",
        topics=["greedy", "heap"],
        tags=["greedy", "heap", "regret"],
        statement="""
`n` stalls stand around a circular plaza; `values[i]` is the profit of stall `i` (it may be negative if the stall loses money). Stall `i` is next to stalls `i-1` and `i+1`, and stall `n-1` is next to stall `0`.

You must open **exactly** `k` stalls, and no two opened stalls may be adjacent. Return the maximum possible total profit.
""",
        constraints="- `2 <= n <= 5 * 10^4`\n- `1 <= k <= n // 2`\n- `-10^4 <= values[i] <= 10^4`",
        hints=["First solve the straight-line version: pick `k` non-adjacent items with maximum sum.", "Greedy with regret: take the best item, then replace it in the heap with `left + right - itself` so a later pick can undo the choice.", "On the ring, any valid choice leaves out stall 0 or stall n-1."],
        editorial="Line version: keep a max-heap over a doubly linked list. Repeatedly pop the best element `v` (skip stale entries), add it, and replace it by a single node of value `left + right - v` (deleting both neighbours); picking that node later means swapping the earlier choice for its two neighbours. Boundary neighbours get a huge negative value so they are never merged in a useful way. Do this `k` times: O(k log n). For the ring, a valid selection never contains both stall 0 and stall n-1, so the answer is the larger of the line answers for `values[1:]` and `values[:-1]`.",
        signature=fn("bestRingPicks", [("values", "int[]"), ("k", "int")], "int"),
        samples=[
            ([[6, 9, 9, 1, 1], 2], "Stalls 0 and 2 give 6 + 9 = 15; every other legal pair is smaller."),
            ([[-3, -1, -4, -2], 1], "Exactly one stall is needed, so take the least bad one."),
        ],
        hidden=lambda rng: [
            [[5, 5], 1], [[-5, -2, -9], 1], [[1, 2, 3, 4], 2], [ints(rng, 7, -20, 20), 3], [ints(rng, 10, -20, 20), 4],
            [ints(rng, 11, -20, 20), 5], [ints(rng, 12, -5, 30), 6], [ints(rng, 1000, -10000, 10000), 300],
            [ints(rng, 50000, -10000, 10000), 25000], [ints(rng, 50000, -10000, 10000), 12000], [ints(rng, 49999, -10000, 10000), 24999],
            [[10000] * 50000, 25000], [[-10000] * 50000, 25000],
        ],
        reference='''
class Solution:
    def bestRingPicks(self, values: List[int], k: int) -> int:
        def line(a, k):
            m = len(a)
            NEG = -10 ** 12
            v = [NEG] + a + [NEG]
            L = list(range(-1, m + 1))
            R = list(range(1, m + 3))
            alive = [True] * (m + 2)
            h = [(-v[i], i) for i in range(1, m + 1)]
            heapq.heapify(h)
            total = 0
            for _ in range(k):
                while True:
                    x, i = heapq.heappop(h)
                    if alive[i] and -x == v[i]:
                        break
                total += v[i]
                l, r = L[i], R[i]
                v[i] = v[l] + v[r] - v[i]
                if l == 0 or r == m + 1:
                    v[i] = NEG
                alive[l] = False
                alive[r] = False
                L[i] = L[l]
                R[i] = R[r]
                if L[i] >= 0:
                    R[L[i]] = i
                if R[i] <= m + 1:
                    L[R[i]] = i
                heapq.heappush(h, (-v[i], i))
            return total
        return max(line(values[1:], k), line(values[:-1], k))
''',
    ),
]
