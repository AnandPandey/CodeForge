"""
CodeForge originals, batch 2: dynamic programming, greedy, intervals, bits, math.
"""
from cf import problem, fn, ints, word


# ---------------------------------------------------------------------------
# generator helpers
# ---------------------------------------------------------------------------
def _tri(rng, rows, lo, hi):
    return [[rng.randint(lo, hi) for _ in range(r + 1)] for r in range(rows)]


def _ivs(rng, n, span, maxlen):
    out = []
    for _ in range(n):
        s = rng.randint(0, span)
        out.append([s, s + rng.randint(1, maxlen)])
    return out


def _is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _prime(rng, lo, hi, mod4):
    start = rng.randint(lo, hi)
    start += (mod4 - start) % 4
    for k in range(200000):
        c = start + 4 * k
        if _is_prime(c):
            return c
    raise RuntimeError("no prime")


def _rings(rng):
    q = [1, 2, 3, 4, 5, 25, 65, 1105, 1000000007 * 0 + 9, 3 * 3 * 5]
    q = [1, 2, 3, 5, 25, 65, 1105, 9, 45, 2 ** 40]
    # big mixed values, all <= 9 * 10^15
    LIM = 9 * 10 ** 15
    p1 = _prime(rng, 10 ** 7, 9 * 10 ** 7, 1)
    p1b = _prime(rng, 10 ** 7, 9 * 10 ** 7, 1)
    p3 = _prime(rng, 10 ** 7, 9 * 10 ** 7, 3)
    q += [p1 * p1b, p1 * p3, p3 * p3, p1 * p1, _prime(rng, 8 * 10 ** 15, 9 * 10 ** 15 - 10 ** 6, 1)]
    big3 = _prime(rng, 10 ** 15, 8 * 10 ** 15, 3)
    q += [big3]
    q += [5 ** 3 * 13 ** 2 * 17 * 29 * 37 * 41 * 53 * 61 * 73 * 89, 2 ** 20 * 3 ** 8 * 5 ** 4 * 7 ** 2 * 13 * 17 * 19 * 23]
    q = [x for x in q if 1 <= x <= LIM]
    rng.shuffle(q)
    return q


PROBLEMS = [
    # ------------------------------------------------------------ DP 1
    problem(
        slug="stage-show-streak-limit",
        title="Stage Show Streak Limit",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["1d-dp", "sliding-window-minimum"],
        statement="""
A theatre festival has `n` acts lined up in a fixed order. Act `i` has an appeal score `appeal[i]`. You choose which acts to perform, and the performed acts keep their original order.

The performers get tired: you may never perform more than `limitRun` acts that are consecutive in the lineup. (Acts you skip split the lineup into separate runs.)

Return the largest possible total appeal of the performed acts.
""",
        constraints="- `1 <= appeal.length <= 10^5`\n- `0 <= appeal[i] <= 10^4`\n- `1 <= limitRun <= 10^5`",
        hints=[
            "Think about which acts you skip instead: every window of `limitRun + 1` neighbouring acts must contain at least one skipped act.",
            "Let `cost[i]` be the cheapest total appeal skipped if act `i` is skipped and the prefix is valid. The previous skipped act lies within the last `limitRun + 1` positions.",
            "The 'minimum over a sliding window' can be maintained with a monotonic deque.",
        ],
        editorial="Add two sentinel skipped positions with appeal 0 at both ends. If `dp[i]` is the minimum total appeal skipped such that position `i` is skipped and everything before is valid, then `dp[i] = appeal[i] + min(dp[j])` over `j` in `[i-limitRun-1, i-1]`, because at most `limitRun` performed acts can sit between consecutive skipped positions. A monotonic deque yields the window minimum in O(1) amortised. The answer is `sum(appeal) - dp[n+1]`. Time O(n).",
        signature=fn("maxShowAppeal", [("appeal", "int[]"), ("limitRun", "int")], "int"),
        samples=[
            ([[5, 6, 2, 8], 1], "No two performed acts may touch, so the best is acts 1 and 3: 6 + 8 = 14."),
            ([[4, 4, 4, 4, 4], 2], "Skip any one middle-ish act, e.g. perform pattern 11011: 4 * 4 = 16."),
        ],
        hidden=lambda rng: [
            [[7], 1], [[0], 3], [[3, 9, 1], 3], [ints(rng, 12, 0, 20), 1], [ints(rng, 15, 0, 50), 2],
            [ints(rng, 30, 0, 100), 4], [[0] * 50, 3], [ints(rng, 100000, 0, 10000), 1],
            [ints(rng, 100000, 0, 10000), 3], [ints(rng, 100000, 0, 10000), 1000], [[10000] * 100000, 7],
            [ints(rng, 100000, 0, 10000), 100000],
        ],
        reference='''
from collections import deque

class Solution:
    def maxShowAppeal(self, appeal: List[int], limitRun: int) -> int:
        n = len(appeal)
        cost = [0] + list(appeal) + [0]
        dp = [0] * (n + 2)
        dq = deque([0])
        for i in range(1, n + 2):
            while dq and dq[0] < i - limitRun - 1:
                dq.popleft()
            dp[i] = cost[i] + dp[dq[0]]
            while dq and dp[dq[-1]] >= dp[i]:
                dq.pop()
            dq.append(i)
        return sum(appeal) - dp[n + 1]
''',
    ),
    # ------------------------------------------------------------ DP 2
    problem(
        slug="zigzag-cable-descent",
        title="Zigzag Cable Descent",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["grid", "state-dp"],
        statement="""
A maintenance robot descends a triangular shaft. Row `r` (starting at row 0) has `r + 1` junctions, and junction `c` of row `r` holds a reading `triangle[r][c]` (it may be negative).

The robot starts at the single junction in row 0 and moves down one row at a time. From junction `c` in row `r` it can step **left** to junction `c` of row `r + 1` or **right** to junction `c + 1` of row `r + 1`.

Every time two consecutive steps go in different directions (left then right, or right then left) that is a *turn*. The robot can afford at most `turns` turns in total.

Return the maximum possible sum of readings over all junctions visited (including the first and last).
""",
        constraints="- `1 <= triangle.length <= 120`\n- `-1000 <= triangle[r][c] <= 1000`\n- `0 <= turns <= 10`",
        hints=[
            "A plain triangle-path DP is not enough: remember how many turns were used and the last direction.",
            "State: (row, column, last direction, turns used).",
        ],
        editorial="Let `f[d][s][c]` be the best sum of a path ending at column `c` of the current row whose last step had direction `d` and which used `s` turns. A step in direction `m` goes to column `c + m` and costs one more turn if `m != d`. The first step has no previous direction so it never costs a turn. Process rows top to bottom; the answer is the maximum over all final states. Time O(rows^2 * turns).",
        signature=fn("bestDescent", [("triangle", "int[][]"), ("turns", "int")], "int"),
        samples=[
            ([[[1], [2, 9], [1, 20, 1]], 0], "Without turns the options are 1+2+1 = 4 and 1+9+1 = 11."),
            ([[[1], [2, 9], [1, 20, 1]], 1], "Step right then left: 1 + 9 + 20 = 30, using one turn."),
        ],
        hidden=lambda rng: [
            [[[5]], 3], [[[1], [-2, -3]], 0], [_tri(rng, 6, -9, 9), 0], [_tri(rng, 8, -20, 20), 2],
            [_tri(rng, 10, -50, 50), 1], [_tri(rng, 12, -5, 5), 10], [_tri(rng, 60, -100, 100), 3],
            [_tri(rng, 120, -1000, 1000), 0], [_tri(rng, 120, -1000, 1000), 10], [_tri(rng, 120, 1, 1000), 5],
            [_tri(rng, 120, -1000, -1), 7],
        ],
        reference='''
class Solution:
    def bestDescent(self, triangle: List[List[int]], turns: int) -> int:
        R = len(triangle)
        if R == 1:
            return triangle[0][0]
        T = turns
        NEG = -10 ** 18
        cur = [[[NEG] * 2 for _ in range(T + 1)] for _ in range(2)]
        v0 = triangle[0][0]
        cur[0][0][0] = v0 + triangle[1][0]
        cur[1][0][1] = v0 + triangle[1][1]
        for r in range(1, R - 1):
            w = r + 2
            nxt = [[[NEG] * w for _ in range(T + 1)] for _ in range(2)]
            row = triangle[r + 1]
            for d in range(2):
                for s in range(T + 1):
                    src = cur[d][s]
                    for c in range(r + 1):
                        v = src[c]
                        if v == NEG:
                            continue
                        for m in range(2):
                            s2 = s + (1 if m != d else 0)
                            if s2 > T:
                                continue
                            nv = v + row[c + m]
                            if nv > nxt[m][s2][c + m]:
                                nxt[m][s2][c + m] = nv
            cur = nxt
        return max(max(x) for d in cur for x in d)
''',
    ),
    # ------------------------------------------------------------ DP 3
    problem(
        slug="drifting-transcript-match",
        title="Drifting Transcript Match",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["string-dp", "banded-dp"],
        statement="""
Two clerks typed up the same recorded speech, `first` and `second`, but each may have dropped or added letters. To compare them you pair up equal letters: a pairing is a set of index pairs `(i, j)` with `first[i] == second[j]` such that both the `i` values and the `j` values strictly increase from one pair to the next.

Because the recording is played at about the same speed for both clerks, a pair is only trusted if the two letters are at nearly the same place: `|i - j| <= drift`.

Return the largest number of pairs in a valid trusted pairing.
""",
        constraints="- `1 <= first.length, second.length <= 10^4`\n- `0 <= drift <= 30`\n- Strings consist of lowercase English letters.",
        hints=[
            "Without the drift rule this is the classic longest-common-subsequence table.",
            "Only cells with `|i - j| <= drift` can ever create a pair, so you only need a band around the diagonal.",
            "Cells just outside the band simply inherit the value of their in-band diagonal neighbour.",
        ],
        editorial="Let `dp[i][j]` be the best pairing of the first `i` letters with the first `j` letters. Matches can only occur on cells with `|i-j| <= drift`, so evaluate only that band. When a transition would read a cell just outside the band, that cell's value equals the in-band diagonal neighbour's value, because a pair using a letter beyond the band is forbidden. Because `dp` is monotone, the answer is the maximum of all band cells. Time O((n+m) * drift).",
        signature=fn("trustedPairs", [("first", "string"), ("second", "string"), ("drift", "int")], "int"),
        samples=[
            (["abcde", "xabcdey", 1], "Every letter of the first string is shifted by exactly one: all 5 pairs are allowed."),
            (["aaab", "baaa", 1], "Pairing a/a at (0,1), (1,2), (2,3) works: 3 pairs; the 'b' letters are too far apart."),
        ],
        hidden=lambda rng: [
            ["a", "a", 0], ["a", "b", 5], ["ab", "ba", 1], ["abcabc", "cabcab", 0],
            [word(rng, 30, "abc"), word(rng, 33, "abc"), 3], [word(rng, 200, "ab"), word(rng, 150, "ab"), 10],
            [word(rng, 500, "abcd"), word(rng, 500, "abcd"), 0],
            [word(rng, 10000, "abcdefghij"), word(rng, 10000, "abcdefghij"), 30],
            [word(rng, 10000, "ab"), word(rng, 9000, "ab"), 25], ["a" * 10000, "a" * 10000, 30],
            [word(rng, 9000, "abc"), word(rng, 10000, "abc"), 12],
        ],
        reference='''
class Solution:
    def trustedPairs(self, first: str, second: str, drift: int) -> int:
        n, m = len(first), len(second)
        prev = [0] * (m + 1)
        cur = [0] * (m + 1)
        best = 0
        for i in range(1, n + 1):
            lo = max(1, i - drift)
            hi = min(m, i + drift)
            if lo > hi:
                break
            ch = first[i - 1]
            cur[lo - 1] = 0 if lo - 1 == 0 else cur[lo - 1]
            for j in range(lo, hi + 1):
                diag = prev[j - 1]
                up = prev[j] if j <= i - 1 + drift else diag
                left = cur[j - 1] if j - 1 >= i - drift else diag
                if j == 1:
                    left = 0
                v = up if up > left else left
                if ch == second[j - 1] and diag + 1 > v:
                    v = diag + 1
                cur[j] = v
                if v > best:
                    best = v
            prev, cur = cur, prev
        return best
''',
    ),
    # ------------------------------------------------------------ DP 4
    problem(
        slug="rush-hour-dish-order",
        title="Rush Hour Dish Order",
        difficulty="HARD",
        topics=["dynamic-programming"],
        tags=["bitmask-dp", "scheduling"],
        statement="""
A single cook must prepare `n` dishes, one after another with no breaks, starting at minute 0. Dish `i` takes `cook[i]` minutes. It is promised to its table by minute `due[i]`; for every minute the dish is finished after that, the restaurant pays `weight[i]` in complaint costs (a dish finished exactly at its due minute costs nothing).

You may cook the dishes in any order. Return the minimum possible total complaint cost.
""",
        constraints="- `1 <= n <= 15` (all three arrays have length `n`)\n- `1 <= cook[i] <= 100`\n- `0 <= due[i] <= 1500`\n- `0 <= weight[i] <= 1000`",
        hints=[
            "The finishing time of a dish depends only on the *set* of dishes cooked before it.",
            "Let `dp[mask]` be the best cost for cooking exactly the dishes in `mask` first. Which dish is cooked last?",
        ],
        editorial="For a set `mask` of dishes cooked first, the last of them finishes at `T(mask) = sum of cook[i]` over the set, whichever order was used. So `dp[mask] = min over i in mask of dp[mask ^ i] + weight[i] * max(0, T(mask) - due[i])`. Precompute `T` with the lowest set bit. The answer is `dp[(1<<n)-1]`. Time O(2^n * n).",
        signature=fn("minRushPenalty", [("cook", "int[]"), ("due", "int[]"), ("weight", "int[]")], "int"),
        samples=[
            ([[3, 2], [3, 2], [5, 5]], "Cook the second dish first: it finishes at minute 2 (on time), then the first finishes at 5, which is 2 minutes late: 2 * 5 = 10. The other order makes the second dish 3 minutes late: 15."),
            ([[4], [10], [7]], "One dish finishing at minute 4 is on time."),
        ],
        time_limit_ms=4000,
        hidden=lambda rng: [
            [[5], [2], [9]], [[1, 1, 1], [0, 0, 0], [1, 2, 3]], [[10, 10], [10, 10], [1, 1000]],
            [ints(rng, 6, 1, 20), ints(rng, 6, 0, 60), ints(rng, 6, 0, 30)],
            [ints(rng, 9, 1, 50), ints(rng, 9, 0, 300), ints(rng, 9, 0, 100)],
            [ints(rng, 12, 1, 100), ints(rng, 12, 0, 800), ints(rng, 12, 0, 1000)],
            [ints(rng, 15, 1, 100), ints(rng, 15, 0, 1500), ints(rng, 15, 0, 1000)],
            [[100] * 15, [0] * 15, ints(rng, 15, 0, 1000)],
            [ints(rng, 15, 1, 100), [1500] * 15, ints(rng, 15, 0, 1000)],
            [ints(rng, 15, 1, 100), ints(rng, 15, 0, 300), [1000] * 15],
            [ints(rng, 15, 1, 100), ints(rng, 15, 0, 1500), [0] * 15],
        ],
        reference='''
class Solution:
    def minRushPenalty(self, cook: List[int], due: List[int], weight: List[int]) -> int:
        n = len(cook)
        full = 1 << n
        tot = [0] * full
        for m in range(1, full):
            lb = m & -m
            tot[m] = tot[m ^ lb] + cook[lb.bit_length() - 1]
        INF = 10 ** 18
        dp = [INF] * full
        dp[0] = 0
        for m in range(1, full):
            f = tot[m]
            best = INF
            mm = m
            while mm:
                lb = mm & -mm
                i = lb.bit_length() - 1
                mm ^= lb
                late = f - due[i]
                c = dp[m ^ lb] + (late * weight[i] if late > 0 else 0)
                if c < best:
                    best = c
            dp[m] = best
        return dp[full - 1]
''',
    ),
    # ------------------------------------------------------------ GREEDY 1
    problem(
        slug="gentle-slope-landscaping",
        title="Gentle Slope Landscaping",
        difficulty="EASY",
        topics=["greedy"],
        tags=["two-pass"],
        statement="""
A row of `n` soil columns has heights `heights[i]`. A new rule says neighbouring columns may differ in height by at most `maxStep`. The only allowed work is to shovel soil off the top of columns, so heights can only go down.

Return the largest total height the whole row can keep after the work is done.
""",
        constraints="- `1 <= heights.length <= 10^5`\n- `0 <= heights[i] <= 10^9`\n- `0 <= maxStep <= 10^9`",
        hints=[
            "Each column limits how tall its neighbours may stay: at most its own height plus `maxStep`.",
            "Sweep left to right capping each column by `left + maxStep`, then right to left.",
        ],
        editorial="Each column `j` caps column `i` at `heights[j] + maxStep * |i-j|`, and the pointwise minimum of all caps (together with its own height) is achievable, so it is the unique best final height for every column. Two sweeps compute it: left to right `h[i] = min(h[i], h[i-1] + maxStep)`, then right to left `h[i] = min(h[i], h[i+1] + maxStep)`. Sum the result (use 64-bit). Time O(n).",
        signature=fn("maxLandscapeTotal", [("heights", "int[]"), ("maxStep", "int")], "long"),
        samples=[
            ([[1, 10, 1], 3], "The middle column drops to 4: 1 + 4 + 1 = 6."),
            ([[5, 0, 9, 2], 4], "Heights become 4, 0, 4, 2 for a total of 10."),
        ],
        hidden=lambda rng: [
            [[0], 0], [[7], 3], [[4, 4, 4], 0], [[1, 100], 0], [[9, 1, 9, 1, 9], 2],
            [ints(rng, 20, 0, 100), 5], [ints(rng, 50, 0, 1000), 0], [ints(rng, 100000, 0, 10 ** 9), 1000],
            [ints(rng, 100000, 0, 10 ** 9), 0], [ints(rng, 100000, 0, 10 ** 9), 10 ** 9],
            [list(range(100000)), 1], [[10 ** 9] * 100000, 5],
        ],
        reference='''
class Solution:
    def maxLandscapeTotal(self, heights: List[int], maxStep: int) -> int:
        h = list(heights)
        n = len(h)
        for i in range(1, n):
            if h[i] > h[i - 1] + maxStep:
                h[i] = h[i - 1] + maxStep
        for i in range(n - 2, -1, -1):
            if h[i] > h[i + 1] + maxStep:
                h[i] = h[i + 1] + maxStep
        return sum(h)
''',
    ),
    # ------------------------------------------------------------ GREEDY 2
    problem(
        slug="latest-chore-start",
        title="Latest Chore Start",
        difficulty="EASY",
        topics=["greedy"],
        tags=["scheduling", "sorting"],
        statement="""
You have `n` chores. Chore `i` takes `durations[i]` minutes and must be completely finished by minute `deadlines[i]` (finishing exactly at the deadline is fine). You will do all the chores back to back, without pauses, in an order of your choice, beginning at some whole minute `S >= 0`.

Return the **latest** start minute `S` that still lets every chore meet its deadline, or `-1` if even starting at minute 0 cannot work.
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `1 <= durations[i] <= 1000`\n- `1 <= deadlines[i] <= 10^9`",
        hints=[
            "For a fixed start, doing chores in order of deadline is never worse.",
            "Chore number `k` (in deadline order) finishes at `S + (sum of the first k durations)`.",
        ],
        editorial="Sort chores by deadline; this order is optimal for feasibility (exchange argument). With prefix durations `P_k`, chore `k` requires `S + P_k <= deadline_k`, so the latest start is `min_k (deadline_k - P_k)`. If that minimum is negative, return -1. Time O(n log n).",
        signature=fn("latestChoreStart", [("durations", "int[]"), ("deadlines", "int[]")], "int"),
        samples=[
            ([[3, 2], [10, 6]], "Do the second chore first: it needs S + 2 <= 6, and the first needs S + 5 <= 10. The latest start is 4."),
            ([[5], [4]], "The chore takes longer than its deadline allows."),
        ],
        hidden=lambda rng: [
            [[1], [1]], [[1], [2]], [[2, 2, 2], [6, 6, 6]], [[2, 2, 2], [5, 6, 6]],
            [ints(rng, 10, 1, 10), ints(rng, 10, 30, 200)],
            [ints(rng, 200, 1, 50), ints(rng, 200, 5000, 20000)],
            [ints(rng, 200, 1, 50), ints(rng, 200, 1, 20000)],
            [ints(rng, 50000, 1, 1000), ints(rng, 50000, 10 ** 8, 10 ** 9)],
            [ints(rng, 50000, 1, 1000), ints(rng, 50000, 1, 10 ** 9)],
            [[1000] * 50000, [10 ** 9] * 50000],
        ],
        reference='''
class Solution:
    def latestChoreStart(self, durations: List[int], deadlines: List[int]) -> int:
        order = sorted(range(len(durations)), key=lambda i: deadlines[i])
        pref = 0
        best = 10 ** 18
        for i in order:
            pref += durations[i]
            v = deadlines[i] - pref
            if v < best:
                best = v
        return best if best >= 0 else -1
''',
    ),
    # ------------------------------------------------------------ GREEDY 3
    problem(
        slug="chain-lamp-resets",
        title="Chain Lamp Resets",
        difficulty="MEDIUM",
        topics=["greedy"],
        tags=["forced-choices", "parity"],
        statement="""
A hallway has `n` lamps in a row, described by a string `lamps` where `'1'` means on and `'0'` means off. Next to every lamp is a button. Pressing the button of lamp `i` flips lamp `i` and also its direct neighbours (lamps `i - 1` and `i + 1`, whichever exist).

Return the minimum number of button presses that turns every lamp off, or `-1` if it cannot be done. (Pressing the same button twice cancels out, so each button is pressed at most once in an optimal plan.)
""",
        constraints="- `1 <= lamps.length <= 10^5`\n- `lamps` contains only `'0'` and `'1'`.",
        hints=[
            "Decide the first button; after that, is any other press still a free choice?",
            "Lamp `i` is affected only by buttons `i - 1`, `i`, `i + 1`; once buttons `i - 1` and `i` are known, button `i + 1` is forced if lamp `i` is to end off.",
            "Try both options for the first button and keep the valid result with fewer presses.",
        ],
        editorial="Let `p[i]` be 1 if button `i` is pressed. Lamp `i` ends off when `s[i] ^ p[i-1] ^ p[i] ^ p[i+1] == 0`, so `p[i+1]` is determined by the earlier presses. Hence the whole plan is determined by `p[0]`. Simulate both values of `p[0]`, check the last lamp, count presses of the valid plans and return the smaller (or -1). Time O(n).",
        signature=fn("minLampPresses", [("lamps", "string")], "int"),
        samples=[
            (["111"], "Pressing the middle button flips all three lamps: 1 press."),
            (["10"], "Pressing either button flips both lamps, so lamp states can only stay equal; it is impossible."),
        ],
        hidden=lambda rng: [
            ["0"], ["1"], ["11"], ["00000"], ["10101"], ["1" * 31],
            [word(rng, 11, "01")], [word(rng, 12, "01")], [word(rng, 13, "01")],
            [_solvable_lamps(rng, 100000)], [_solvable_lamps(rng, 99998)], [word(rng, 100000, "01")],
            [_solvable_lamps(rng, 99999)],
        ],
        reference='''
class Solution:
    def minLampPresses(self, lamps: str) -> int:
        n = len(lamps)
        s = [1 if c == "1" else 0 for c in lamps]
        best = -1
        for first in (0, 1):
            p = [0] * n
            p[0] = first
            for i in range(n - 1):
                prev = p[i - 1] if i > 0 else 0
                p[i + 1] = s[i] ^ prev ^ p[i]
            last_prev = p[n - 2] if n > 1 else 0
            if s[n - 1] ^ last_prev ^ p[n - 1] == 0:
                cnt = sum(p)
                if best == -1 or cnt < best:
                    best = cnt
        return best
''',
    ),
    # ------------------------------------------------------------ INTERVALS 1
    problem(
        slug="exact-crowd-duration",
        title="Exact Crowd Duration",
        difficulty="MEDIUM",
        topics=["intervals"],
        tags=["sweep-line"],
        statement="""
A museum logs visits as half-open time intervals: visit `[start, end)` means the visitor is inside from minute `start` up to but not including minute `end`.

Given all visits and a number `k`, return the total number of minutes during which **exactly `k`** visitors were inside.
""",
        constraints="- `1 <= visits.length <= 5 * 10^4`\n- `visits[i] = [start, end]` with `0 <= start < end <= 10^9`\n- `1 <= k <= visits.length`",
        hints=[
            "Between two consecutive 'interesting' times the number of visitors is constant.",
            "Turn every visit into two events (+1 at start, -1 at end), sort them and sweep.",
        ],
        editorial="Create events `(start, +1)` and `(end, -1)` and sort by time. Sweep with a running count; every time the sweep moves from one distinct time to the next, add the gap to the answer if the current count equals `k`, then apply the event. Because intervals are half-open, ties at the same time need no special order. Time O(n log n).",
        signature=fn("minutesWithExactly", [("visits", "int[][]"), ("k", "int")], "int"),
        samples=[
            ([[[0, 4], [2, 6], [3, 5]], 2], "Counts per minute range: [0,2)=1, [2,3)=2, [3,4)=3, [4,5)=2, [5,6)=1. Exactly two inside: 1 + 1 = 2 minutes."),
            ([[[0, 4], [2, 6], [3, 5]], 1], "Exactly one visitor: [0,2) and [5,6) give 3 minutes."),
        ],
        hidden=lambda rng: [
            [[[0, 1]], 1], [[[0, 5], [5, 9]], 1], [[[0, 5], [5, 9]], 2], [[[1, 10], [1, 10], [1, 10]], 3],
            [_ivs(rng, 10, 20, 8), 2], [_ivs(rng, 200, 100, 30), 5], [_ivs(rng, 200, 1000, 10), 1],
            [_ivs(rng, 50000, 10 ** 9 - 10 ** 6, 10 ** 6), 1], [_ivs(rng, 50000, 10 ** 6, 5000), 100],
            [_ivs(rng, 50000, 10 ** 5, 100000), 700], [_ivs(rng, 50000, 10 ** 9 - 5000, 5000), 3],
        ],
        reference='''
class Solution:
    def minutesWithExactly(self, visits: List[List[int]], k: int) -> int:
        events = []
        for s, e in visits:
            events.append((s, 1))
            events.append((e, -1))
        events.sort()
        total = 0
        cnt = 0
        prev = 0
        for pos, delta in events:
            if cnt == k:
                total += pos - prev
            cnt += delta
            prev = pos
        return total
''',
    ),
    # ------------------------------------------------------------ INTERVALS 2
    problem(
        slug="double-cancellation-savings",
        title="Double Cancellation Savings",
        difficulty="HARD",
        topics=["intervals"],
        tags=["sweep-line", "coverage"],
        statement="""
A rental hall has `n` bookings, each a half-open interval `[start, end)` of minutes. Several bookings may overlap. The hall is "busy" in a minute if at least one booking covers it.

A storm forces you to cancel exactly two bookings (if there is only one booking, cancel it). Return the smallest possible number of busy minutes that remain after the cancellations.
""",
        constraints="- `1 <= bookings.length <= 5 * 10^4`\n- `0 <= start < end <= 10^9`",
        hints=[
            "Compute the total busy time first, then think about how much each cancellation removes.",
            "A minute only disappears if every booking covering it is cancelled. Look at minutes covered by exactly one booking, and by exactly two.",
            "Sweep once and record, for each booking, its uniquely covered length, and for each pair, the length covered by exactly that pair.",
        ],
        editorial="Sweep over event points while maintaining the set of active bookings. For every gap with exactly one active booking `i`, add its length to `solo[i]`; with exactly two active bookings `{i, j}`, add it to `both[(i, j)]` (there are only O(n) segments, so only O(n) pairs ever appear). Cancelling `{i, j}` removes `solo[i] + solo[j] + both[(i, j)]` busy minutes. The best pair is either one recorded in `both`, or the two bookings with the largest `solo` values. Answer: `union - best`. Time O(n log n).",
        signature=fn("busyAfterCancelling", [("bookings", "int[][]")], "int"),
        samples=[
            ([[[0, 4], [2, 6], [8, 9]]], "Busy time is 6 + 1 = 7. Cancelling the first two bookings leaves only [8,9): 1 minute."),
            ([[[0, 5], [0, 5], [0, 5]]], "Three identical bookings: cancelling two leaves one, which still covers 5 minutes."),
        ],
        hidden=lambda rng: [
            [[[3, 7]]], [[[0, 5], [3, 9]]], [[[0, 10], [2, 4], [5, 6]]], [[[0, 5], [0, 5], [0, 5], [0, 5]]],
            [_ivs(rng, 8, 20, 6)], [_ivs(rng, 30, 40, 12)], [_ivs(rng, 300, 200, 40)],
            [_ivs(rng, 300, 10 ** 9 - 1000, 1000)], [_ivs(rng, 50000, 10 ** 6, 40)],
            [_ivs(rng, 50000, 10 ** 9 - 10 ** 6, 10 ** 6)], [_ivs(rng, 50000, 10 ** 5, 3000)],
        ],
        reference='''
class Solution:
    def busyAfterCancelling(self, bookings: List[List[int]]) -> int:
        n = len(bookings)
        events = []
        for i, (s, e) in enumerate(bookings):
            events.append((s, 1, i))
            events.append((e, 0, i))
        events.sort()
        active = set()
        solo = [0] * n
        both = {}
        union = 0
        prev = 0
        for pos, kind, i in events:
            if active and pos > prev:
                seg = pos - prev
                union += seg
                if len(active) == 1:
                    for a in active:
                        solo[a] += seg
                elif len(active) == 2:
                    a, b = sorted(active)
                    both[(a, b)] = both.get((a, b), 0) + seg
            if kind == 1:
                active.add(i)
            else:
                active.discard(i)
            prev = pos
        if n == 1:
            return 0
        top = sorted(solo, reverse=True)
        best = top[0] + top[1]
        for (a, b), v in both.items():
            c = solo[a] + solo[b] + v
            if c > best:
                best = c
        return union - best
''',
    ),
    # ------------------------------------------------------------ BITS
    problem(
        slug="strongest-shared-switches",
        title="Strongest Shared Switches",
        difficulty="MEDIUM",
        topics=["bit-manipulation", "greedy"],
        tags=["bitwise-and"],
        statement="""
Each of `n` machines is described by a number `settings[i]`: the binary digits are switches, and a `1` means that switch is on. You must pick exactly `k` different machines. The *shared* switches of a pick are those that are on in **every** picked machine, and the pick's strength is the number whose binary digits are exactly the shared switches (the bitwise AND of the picked numbers).

Return the maximum strength over all picks of exactly `k` machines.
""",
        constraints="- `1 <= k <= n <= 10^5`\n- `0 <= settings[i] < 2^30`",
        hints=[
            "A higher switch is worth more than all lower switches combined.",
            "Build the answer from the highest bit down: can a candidate pattern be a subset of the bits of at least `k` machines?",
        ],
        editorial="Start with `ans = 0`. For bit `b` from 29 down to 0, tentatively set `cand = ans | (1 << b)` and count machines with `settings[i] & cand == cand`. If at least `k` machines qualify, keep `cand` as the new `ans`, because any `k` of those machines have an AND containing `cand`, and higher bits dominate lower ones. The final `ans` is achievable by taking any `k` qualifying machines. Time O(30 * n).",
        signature=fn("maxSharedStrength", [("settings", "int[]"), ("k", "int")], "int"),
        samples=[
            ([[12, 10, 14, 6], 2], "Picking 12 (1100) and 14 (1110) gives 1100 = 12."),
            ([[5, 3, 6], 3], "All three together: 101 & 011 & 110 = 0."),
        ],
        hidden=lambda rng: [
            [[0], 1], [[7], 1], [[7, 7], 2], [[1, 2, 4], 2], [ints(rng, 10, 0, 63), 3],
            [ints(rng, 50, 0, 1023), 5], [ints(rng, 100, 0, 2 ** 30 - 1), 2],
            [ints(rng, 100000, 0, 2 ** 30 - 1), 1], [ints(rng, 100000, 0, 2 ** 30 - 1), 3],
            [ints(rng, 100000, 2 ** 29, 2 ** 30 - 1), 500], [ints(rng, 100000, 0, 2 ** 30 - 1), 100000],
            [[2 ** 30 - 1] * 100000, 99999],
        ],
        reference='''
class Solution:
    def maxSharedStrength(self, settings: List[int], k: int) -> int:
        ans = 0
        for b in range(29, -1, -1):
            cand = ans | (1 << b)
            cnt = 0
            for v in settings:
                if v & cand == cand:
                    cnt += 1
            if cnt >= k:
                ans = cand
        return ans
''',
    ),
    # ------------------------------------------------------------ MATH 1
    problem(
        slug="lantern-disc-lattice-count",
        title="Lantern Disc Lattice Count",
        difficulty="EASY",
        topics=["math-geometry"],
        tags=["lattice", "counting"],
        statement="""
A festival ground is a grid of posts at every integer point `(x, y)` (negative coordinates included). A lantern at the origin lights every post whose distance from the origin is at most `radius`: that is, every integer point with `x*x + y*y <= radius*radius`.

Return how many posts are lit.
""",
        constraints="- `0 <= radius <= 10^6`",
        hints=[
            "Fix `x`. How many integer `y` satisfy `y*y <= radius*radius - x*x`?",
            "Use an exact integer square root (avoid floating point errors) and the symmetry `x <-> -x`.",
        ],
        editorial="For every `x` in `[-radius, radius]` the valid `y` values are `-t..t` with `t = isqrt(radius^2 - x^2)`, giving `2t + 1` posts. Use symmetry: `(2r + 1) + 2 * sum_{x=1..r} (2*isqrt(r^2-x^2) + 1)`. Time O(radius). The result can exceed 32 bits, so use 64-bit integers.",
        signature=fn("countLitPosts", [("radius", "int")], "long"),
        samples=[
            ([1], "The origin and its four direct neighbours: 5."),
            ([2], "The disc of radius 2 contains 13 integer points."),
        ],
        hidden=lambda rng: [
            [0], [3], [5], [10], [99], [1000], [12345], [100000], [999999], [1000000], [707107],
        ],
        reference='''
from math import isqrt

class Solution:
    def countLitPosts(self, radius: int) -> int:
        r = radius
        total = 2 * r + 1
        r2 = r * r
        acc = 0
        for x in range(1, r + 1):
            acc += 2 * isqrt(r2 - x * x) + 1
        return total + 2 * acc
''',
    ),
    # ------------------------------------------------------------ MATH 2
    problem(
        slug="pylon-ring-placements",
        title="Pylon Ring Placements",
        difficulty="HARD",
        topics=["math-geometry"],
        tags=["number-theory", "sum-of-two-squares", "factorization"],
        statement="""
A power company puts pylons only on integer grid points `(x, y)` (negative coordinates allowed). For each planned ring, given by a number `N`, the pylons must lie on the circle `x*x + y*y = N` around the origin.

For every query `N` in `rings`, return how many integer grid points lie exactly on that circle. Return the answers in the same order.
""",
        constraints="- `1 <= rings.length <= 20`\n- `1 <= rings[i] <= 9 * 10^15`",
        hints=[
            "Looping over `x` up to `sqrt(N)` is far too slow for the largest values.",
            "The count of ways to write `N` as a sum of two squares depends only on the prime factorisation of `N`.",
            "A prime `p = 3 (mod 4)` with an odd exponent makes the answer 0. Otherwise the answer is `4` times the product of `(e + 1)` over primes `p = 1 (mod 4)` with exponent `e`.",
            "You need a fast factorisation for numbers near `10^16`: Miller-Rabin plus Pollard's rho, or trial division up to the cube root combined with a primality / perfect-square check on what is left.",
        ],
        editorial="By Jacobi's two-square theorem the number of integer solutions of `x^2 + y^2 = N` is `4 * (d1(N) - d3(N))`, which equals 0 if some prime `p = 3 (mod 4)` divides `N` to an odd power, and otherwise `4 * prod (e_p + 1)` over primes `p = 1 (mod 4)` (the prime 2 contributes nothing). Factor each `N` with trial division by small primes followed by Miller-Rabin and Pollard's rho for the large cofactor. Time is about O(N^(1/4)) per query.",
        signature=fn("countRingPoints", [("rings", "long[]")], "long[]"),
        samples=[
            ([[1, 2, 3, 25]], "N=1: (+-1,0),(0,+-1) = 4. N=2: (+-1,+-1) = 4. N=3: none. N=25: (+-5,0),(0,+-5),(+-3,+-4),(+-4,+-3) = 12."),
        ],
        time_limit_ms=4000,
        hidden=lambda rng: [
            [[4]], [[5, 10, 13, 65, 1105]], [[9, 45, 2 ** 40, 3 ** 20]], [[999999999999999, 1000000000000, 123456789012345]],
            [_rings(rng)], [_rings(rng)], [_rings(rng)[:5]], [[9 * 10 ** 15, 9 * 10 ** 15 - 1, 8999999999999999 - 2, 6 * 10 ** 15]],
            [[2 ** 52, 2 ** 52 + 1, 3 ** 33, 5 ** 22]],
        ],
        reference='''
class Solution:
    def countRingPoints(self, rings: List[int]) -> List[int]:
        from math import gcd

        def is_prime(n):
            if n < 2:
                return False
            for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
                if n % p == 0:
                    return n == p
            d, s = n - 1, 0
            while d % 2 == 0:
                d //= 2
                s += 1
            for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
                x = pow(a, d, n)
                if x == 1 or x == n - 1:
                    continue
                for _ in range(s - 1):
                    x = x * x % n
                    if x == n - 1:
                        break
                else:
                    return False
            return True

        def rho(n):
            if n % 2 == 0:
                return 2
            c = 1
            while True:
                x = y = 2
                d = 1
                while d == 1:
                    x = (x * x + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    d = gcd(abs(x - y), n)
                if d != n:
                    return d
                c += 1

        def factor(n, out):
            if n == 1:
                return
            if is_prime(n):
                out[n] = out.get(n, 0) + 1
                return
            d = rho(n)
            factor(d, out)
            factor(n // d, out)

        res = []
        for n in rings:
            f = {}
            for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
                while n % p == 0:
                    f[p] = f.get(p, 0) + 1
                    n //= p
            factor(n, f)
            ans = 4
            for p, e in f.items():
                if p % 4 == 3:
                    if e % 2 == 1:
                        ans = 0
                        break
                elif p % 4 == 1:
                    ans *= e + 1
            res.append(ans)
        return res
''',
    ),
]


def _solvable_lamps(rng, n):
    s = [0] * n
    for i in range(n):
        if rng.random() < 0.5:
            for j in (i - 1, i, i + 1):
                if 0 <= j < n:
                    s[j] ^= 1
    return "".join(map(str, s))
