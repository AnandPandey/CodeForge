"""
CodeForge originals: intervals, bit manipulation and math / geometry.
"""
import math
from cf import problem, fn

MOD = 10**9 + 7


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def _iv(rng, n, T, maxlen):
    out = []
    for _ in range(n):
        s = rng.randint(0, T - 1)
        out.append([s, min(T, s + rng.randint(1, maxlen))])
    return out


def _closed(rng, n, T, maxlen):
    out = []
    for _ in range(n):
        l = rng.randint(0, T)
        out.append([l, min(T, l + rng.randint(0, maxlen))])
    return out


def _lights(rng, n, L, maxlen, max_cost, feasible=True):
    panels = []
    if feasible:
        x = 0
        while x < L:
            r = min(L, x + rng.randint(1, maxlen))
            l = max(0, x - rng.randint(0, maxlen // 2))
            panels.append([l, r, rng.randint(1, max_cost)])
            x = r
    while len(panels) < n:
        l = rng.randint(0, L - 1)
        panels.append([l, min(L, l + rng.randint(1, maxlen)), rng.randint(1, max_cost)])
    rng.shuffle(panels)
    return [L, panels]


def _star(rng, n, R):
    """Star-shaped simple polygon with integer vertices around the origin."""
    while True:
        seen = {}
        for i in range(n):
            th = 2 * math.pi * (i + rng.random()) / n
            r = rng.randint(max(2, R // 3), R)
            x, y = round(r * math.cos(th)), round(r * math.sin(th))
            if x == 0 and y == 0:
                continue
            g = math.gcd(abs(x), abs(y))
            seen.setdefault((x // g, y // g), (x, y))
        pts = sorted(seen.values(), key=lambda p: math.atan2(p[1], p[0]))
        if len(pts) < 3:
            continue
        ok = all(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[i][1] * pts[(i + 1) % len(pts)][0] > 0 for i in range(len(pts)))
        if not ok:
            continue
        if rng.random() < 0.5:
            pts.reverse()
        k = rng.randrange(len(pts))
        pts = pts[k:] + pts[:k]
        return [[x, y] for x, y in pts]


def _span_values(rng, n, rank, bits=30):
    basis = [rng.randint(1, (1 << bits) - 1) for _ in range(rank)]
    out = []
    for _ in range(n):
        v = 0
        for b in basis:
            if rng.random() < 0.5:
                v ^= b
        out.append(v)
    return out


def _lanes(rng, n, hi):
    return [[rng.randint(0, hi) for _ in range(n)] for _ in range(n)]


PROBLEMS = [
    # ------------------------------------------------------------------ intervals
    problem(
        slug="longest-quiet-stretch",
        title="Longest Quiet Stretch",
        difficulty="EASY",
        topics=["intervals"],
        tags=["sorting", "merge"],
        statement="""
A studio is open from time `0` to time `dayLength`. Each entry `[start, end]` in `busy` is a recording session occupying the half-open window `[start, end)`. Sessions may overlap, repeat or arrive in any order.

A *quiet stretch* is an unbroken period inside `[0, dayLength)` during which no session is running. Return the length of the longest quiet stretch, or `0` if the studio is never quiet.
""",
        constraints="- `1 <= dayLength <= 10^9`\n- `0 <= busy.length <= 10^5`\n- `0 <= start < end <= dayLength`",
        hints=["Sort the sessions by start time.", "Keep the furthest end time seen so far; any gap between it and the next start is a quiet candidate.", "Do not forget the quiet time before the first session and after the last one."],
        editorial="Sort by start. Track `reach`, the maximum end time among sessions already processed (initially 0). Before each session the gap `start - reach` (if positive) is a candidate; then update `reach`. Finally consider `dayLength - reach`. O(n log n).",
        signature=fn("longestQuietStretch", [("dayLength", "int"), ("busy", "int[][]")], "int"),
        samples=[
            ([10, [[1, 3], [2, 4], [7, 8]]], "Quiet windows are [0,1), [4,7) and [8,10); the longest has length 3."),
            ([5, [[0, 5]]], "The studio is busy the whole day."),
        ],
        hidden=lambda rng: [
            [1, []],
            [1, [[0, 1]]],
            [100, []],
            [20, [[5, 6], [5, 6], [0, 2], [18, 20]]],
            [50, [[10, 20], [20, 30], [30, 40]]],
            [1000, _iv(rng, 30, 1000, 40)],
            [10**9, _iv(rng, 1000, 10**9, 10**6)],
            [10**9, _iv(rng, 100000, 10**9, 5000)],
            [10**9, _iv(rng, 100000, 10**9, 10**9)],
            [10**9, [[10**8, 10**9 - 5]]],
        ],
        reference='''
class Solution:
    def longestQuietStretch(self, dayLength: int, busy: List[List[int]]) -> int:
        reach = 0
        best = 0
        for s, e in sorted(busy):
            if s - reach > best:
                best = s - reach
            if e > reach:
                reach = e
        return max(best, dayLength - reach)
''',
    ),
    problem(
        slug="lone-lamp-cells",
        title="Lone Lamp Cells",
        difficulty="MEDIUM",
        topics=["intervals"],
        tags=["sweep-line"],
        statement="""
A long corridor is divided into unit cells numbered with non-negative integers. Each lamp `[left, right]` in `lamps` lights every cell from `left` to `right`, both ends included.

A cell is *lone-lit* when it is lit by exactly one lamp (two identical lamps count as two lamps). Return how many cells are lone-lit.
""",
        constraints="- `1 <= lamps.length <= 10^5`\n- `0 <= left <= right <= 10^9`",
        hints=["The corridor is far too long to simulate cell by cell.", "Turn each lamp into two events: +1 at `left` and -1 at `right + 1`.", "Sort the event positions; between consecutive positions the number of lamps is constant."],
        editorial="Collect a difference map: `+1` at `left`, `-1` at `right + 1`. Walk the sorted positions keeping the running lamp count; whenever the count is exactly 1 add the distance to the next event position. O(n log n).",
        signature=fn("loneLitCells", [("lamps", "int[][]")], "int"),
        samples=[
            ([[[1, 4], [3, 6]]], "Cells 1,2 and 5,6 are lit once; cells 3,4 are lit twice."),
            ([[[2, 2], [2, 2]]], "Both lamps light the same single cell, so nothing is lone-lit."),
        ],
        hidden=lambda rng: [
            [[[0, 0]]],
            [[[0, 10**9]]],
            [[[0, 10**9], [0, 10**9]]],
            [[[1, 3], [4, 6], [7, 9]]],
            [[[5, 10], [1, 20], [8, 8]]],
            [_closed(rng, 20, 30, 8)],
            [_closed(rng, 2000, 10**6, 5000)],
            [_closed(rng, 100000, 10**9, 10**4)],
            [_closed(rng, 100000, 10**9, 10**8)],
        ],
        reference='''
class Solution:
    def loneLitCells(self, lamps: List[List[int]]) -> int:
        diff = {}
        for l, r in lamps:
            diff[l] = diff.get(l, 0) + 1
            diff[r + 1] = diff.get(r + 1, 0) - 1
        keys = sorted(diff)
        cur = 0
        total = 0
        for i in range(len(keys) - 1):
            cur += diff[keys[i]]
            if cur == 1:
                total += keys[i + 1] - keys[i]
        return total
''',
    ),
    problem(
        slug="earliest-peak-overlap",
        title="Earliest Peak Overlap",
        difficulty="MEDIUM",
        topics=["intervals"],
        tags=["sweep-line"],
        statement="""
A streaming service logs viewer sessions as `[join, leave]`: the viewer is watching during the half-open interval `[join, leave)`, so a viewer who leaves at time `t` and another who joins at time `t` are never counted together.

Return `[t, c]` where `c` is the largest number of viewers watching at the same moment, and `t` is the **earliest** integer time at which exactly `c` viewers are watching.
""",
        constraints="- `1 <= sessions.length <= 10^5`\n- `0 <= join < leave <= 10^9`",
        hints=["Only the times where somebody joins or leaves can change the audience size.", "At a shared timestamp, apply all departures and arrivals together before measuring.", "Record the time only when you strictly beat the best count so far, to get the earliest one."],
        editorial="Build a net-change map: `+1` at join, `-1` at leave. Sweep the sorted timestamps maintaining the audience; when it exceeds the best seen, store `[time, audience]`. Because half-open intervals are used, net changes at one timestamp are applied together. O(n log n).",
        signature=fn("earliestPeak", [("sessions", "int[][]")], "int[]"),
        samples=[
            ([[[1, 5], [2, 6], [5, 8]]], "At time 2 two viewers watch; at time 5 viewer one has left as viewer three joins, so the peak of 2 is first reached at 2."),
            ([[[3, 4]]], "A single viewer: peak 1 from time 3."),
        ],
        hidden=lambda rng: [
            [[[0, 1]]],
            [[[0, 5], [5, 10], [10, 15]]],
            [[[0, 10**9], [0, 10**9], [1, 2]]],
            [[[4, 9], [4, 9], [1, 4], [1, 4], [1, 4]]],
            [_iv(rng, 15, 40, 12)],
            [_iv(rng, 3000, 10**4, 300)],
            [_iv(rng, 100000, 10**9, 10**6)],
            [_iv(rng, 100000, 10**9, 10**9)],
            [_iv(rng, 100000, 10**5, 50)],
        ],
        reference='''
class Solution:
    def earliestPeak(self, sessions: List[List[int]]) -> List[int]:
        diff = {}
        for a, b in sessions:
            diff[a] = diff.get(a, 0) + 1
            diff[b] = diff.get(b, 0) - 1
        cur = 0
        best = [0, 0]
        for t in sorted(diff):
            cur += diff[t]
            if cur > best[1]:
                best = [t, cur]
        return best
''',
    ),
    problem(
        slug="cheapest-stage-lighting",
        title="Cheapest Stage Lighting",
        difficulty="HARD",
        topics=["intervals", "dynamic-programming"],
        tags=["interval-cover", "fenwick-tree"],
        statement="""
A stage occupies the segment `[0, length]` of a number line. A rental company offers panels `[left, right, cost]`; hiring a panel lights the continuous segment `[left, right]`. Panels may overlap, and two panels that merely touch (one ends exactly where the next begins) leave no dark spot between them.

Return the minimum total cost of a set of panels whose lit segments together cover every point of `[0, length]`, or `-1` if no set can.
""",
        constraints="- `1 <= length <= 10^9`\n- `1 <= panels.length <= 5 * 10^4`\n- `0 <= left < right <= length`\n- `1 <= cost <= 10^9`",
        hints=["Let `best(x)` be the cheapest way to light `[0, x]`. It never decreases as `x` grows.", "Process panels in order of `left`. A panel can follow any earlier choice that already reaches at least `left`.", "Keep, for each reachable right end, the cheapest cost to get there, and query the minimum over all right ends `>= left` with a Fenwick tree on compressed coordinates."],
        editorial="Sort panels by `left`. Maintain `cost[r]` = cheapest known way to light `[0, r]` (compressed coordinates, with `cost[0] = 0`). For panel `(l, r, c)` the cheapest predecessor is the minimum `cost[x]` over `x >= l`; update `cost[r]` with that plus `c`. A Fenwick tree supporting suffix-minimum queries and point-minimum updates gives O(n log n). The answer is the minimum over `x >= length`, or -1 when none exists.",
        signature=fn("cheapestLighting", [("length", "int"), ("panels", "int[][]")], "long"),
        samples=[
            ([10, [[0, 6, 5], [4, 10, 7], [0, 10, 20]]], "Panels one and two overlap and together cover the stage for 12, cheaper than the single 20 panel."),
            ([5, [[0, 2, 1], [3, 5, 1]]], "The gap between 2 and 3 can never be lit."),
            ([5, [[0, 2, 1], [2, 5, 1]]], "Touching panels leave no dark spot."),
        ],
        hidden=lambda rng: [
            [1, [[0, 1, 7]]],
            [10, [[1, 10, 1]]],
            [10, [[0, 9, 1]]],
            [8, [[0, 4, 3], [4, 8, 3], [0, 8, 7], [2, 6, 1]]],
            [30, [[0, 10, 5], [5, 15, 5], [10, 20, 5], [15, 25, 5], [20, 30, 5], [0, 30, 100]]],
            _lights(rng, 60, 200, 40, 20),
            _lights(rng, 2000, 10**6, 2000, 10**9),
            _lights(rng, 50000, 10**6, 100, 10**9),
            _lights(rng, 50000, 10**9, 10**8, 10**9),
            _lights(rng, 50000, 10**9, 2000, 1000, feasible=False),
            _lights(rng, 50000, 10**6, 60, 50),
        ],
        reference='''
from bisect import bisect_left

class Solution:
    def cheapestLighting(self, length: int, panels: List[List[int]]) -> int:
        xs = sorted(set([0] + [p[1] for p in panels]))
        if xs[-1] < length:
            return -1
        m = len(xs)
        INF = float("inf")
        tree = [INF] * (m + 1)

        def update(i, v):
            p = m - i
            while p <= m:
                if v < tree[p]:
                    tree[p] = v
                p += p & -p

        def query(j):
            p = m - j
            res = INF
            while p > 0:
                if tree[p] < res:
                    res = tree[p]
                p -= p & -p
            return res

        update(0, 0)
        for l, r, c in sorted(panels):
            q = query(bisect_left(xs, l))
            if q != INF:
                update(bisect_left(xs, r), q + c)
        res = query(bisect_left(xs, length))
        return -1 if res == INF else res
''',
    ),
    problem(
        slug="tangled-bookings",
        title="Tangled Bookings",
        difficulty="MEDIUM",
        topics=["intervals"],
        tags=["sorting", "sweep-line"],
        statement="""
A rental hall records bookings as `[start, end]`, each occupying the half-open window `[start, end)`. Two bookings *clash* when their windows share at least one moment in time (a booking that ends at time `t` does not clash with one that starts at `t`).

Return how many bookings clash with at least one other booking.
""",
        constraints="- `1 <= bookings.length <= 10^5`\n- `0 <= start < end <= 10^9`",
        hints=["Sort the bookings by start time.", "A booking clashes with an earlier one if the largest end seen before it exceeds its start.", "It clashes with a later one if the very next start (in sorted order) is before its end."],
        editorial="Sort by start. Precompute the running maximum end over earlier bookings. Booking `i` clashes backward if that maximum is greater than `start_i`, and forward if `start_{i+1} < end_i` (the next start is the smallest later start). Count the bookings where either holds. O(n log n).",
        signature=fn("countTangled", [("bookings", "int[][]")], "int"),
        samples=[
            ([[[1, 4], [3, 5], [5, 8], [9, 10]]], "Only the first two clash; [5,8) merely touches [3,5)."),
            ([[[2, 6], [2, 6], [3, 4]]], "All three clash with each other."),
        ],
        hidden=lambda rng: [
            [[[0, 1]]],
            [[[0, 5], [5, 10], [10, 15]]],
            [[[0, 100], [10, 20], [30, 40], [50, 60], [100, 101]]],
            [[[7, 9], [7, 9]]],
            [_iv(rng, 20, 60, 6)],
            [_iv(rng, 2000, 5000, 20)],
            [_iv(rng, 100000, 10**9, 5000)],
            [_iv(rng, 100000, 10**9, 10**9)],
            [[[i * 2, i * 2 + 2] for i in range(100000)]],
        ],
        reference='''
class Solution:
    def countTangled(self, bookings: List[List[int]]) -> int:
        b = sorted(bookings)
        n = len(b)
        maxEnd = 0
        count = 0
        for i in range(n):
            s, e = b[i]
            back = i > 0 and maxEnd > s
            fwd = i + 1 < n and b[i + 1][0] < e
            if back or fwd:
                count += 1
            if e > maxEnd:
                maxEnd = e
        return count
''',
    ),
    # ------------------------------------------------------------------ bit manipulation
    problem(
        slug="bit-transition-counts",
        title="Bit Transition Counts",
        difficulty="EASY",
        topics=["bit-manipulation"],
        tags=["xor", "popcount"],
        statement="""
Write a positive integer in binary with no leading zeros. Its *transition count* is the number of places where two neighbouring bits differ. For example `10` is `1010` and has 3 transitions, while `7` is `111` and has 0.

For every number in `nums`, return its transition count, in the same order.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `1 <= nums[i] <= 2^31 - 1`",
        hints=["Compare the number with itself shifted right by one bit.", "`x ^ (x >> 1)` has a 1 exactly where neighbouring bits differ, plus the leading 1 of x itself."],
        editorial="`x ^ (x >> 1)` marks each position where a bit differs from the bit above it; the topmost bit always differs from the implicit 0 above, so subtract one from the popcount. O(n) overall.",
        signature=fn("transitionCounts", [("nums", "int[]")], "int[]"),
        samples=[
            ([[10, 7, 1, 8]], "1010 -> 3, 111 -> 0, 1 -> 0, 1000 -> 1."),
        ],
        hidden=lambda rng: [
            [[1]],
            [[2, 3, 4, 5, 6, 7]],
            [[2**31 - 1, 2**30, 2**30 + 1, 0x55555555, 0x2AAAAAAA]],
            [[rng.randint(1, 100) for _ in range(50)]],
            [[rng.randint(1, 2**31 - 1) for _ in range(1000)]],
            [[rng.randint(1, 2**31 - 1) for _ in range(100000)]],
            [[1 << rng.randint(0, 30) for _ in range(100000)]],
        ],
        reference='''
class Solution:
    def transitionCounts(self, nums: List[int]) -> List[int]:
        return [bin(x ^ (x >> 1)).count("1") - 1 for x in nums]
''',
    ),
    problem(
        slug="disjoint-mask-pairs",
        title="Disjoint Mask Pairs",
        difficulty="MEDIUM",
        topics=["bit-manipulation", "dynamic-programming"],
        tags=["subset-sum-over-subsets", "counting"],
        statement="""
Each number in `masks` describes a set of switches: bit `b` is 1 when switch `b` is turned on. Two masks are *disjoint* when they have no switch turned on in common, i.e. `masks[i] & masks[j] == 0`.

Count the index pairs `i < j` whose masks are disjoint.
""",
        constraints="- `2 <= masks.length <= 10^5`\n- `0 <= masks[i] < 2^16`",
        hints=["Checking all pairs is 5 * 10^9 comparisons for the largest input.", "`a & b == 0` means `b` is a subset of the complement of `a`.", "Count how many masks are subsets of each mask with a sum-over-subsets table, then look up the complement of every mask."],
        editorial="Let `f[x]` be the number of times value x occurs and `S[m]` the number of masks that are subsets of m (subset-sum DP: for each bit, `S[m] += S[m without bit]`). The ordered count is `sum f[x] * S[~x]`. A mask is paired with itself only when it is 0, so subtract `f[0]` and halve. O(2^16 * 16 + n).",
        signature=fn("countDisjointPairs", [("masks", "int[]")], "long"),
        samples=[
            ([[1, 2, 3, 4]], "Disjoint pairs: (1,2), (1,4), (2,4), (3,4)."),
            ([[0, 0, 5]], "Zero is disjoint with everything: 3 pairs."),
        ],
        hidden=lambda rng: [
            [[0, 0]],
            [[65535, 65535, 1]],
            [[0] * 100000],
            [[1 << rng.randint(0, 15) for _ in range(50)]],
            [[rng.randint(0, 255) for _ in range(300)]],
            [[rng.randint(0, 65535) for _ in range(100000)]],
            [[rng.choice([1, 2, 4, 8, 16, 3, 12, 48, 0]) for _ in range(100000)]],
            [[(1 << rng.randint(0, 15)) | (1 << rng.randint(0, 15)) for _ in range(100000)]],
        ],
        reference='''
class Solution:
    def countDisjointPairs(self, masks: List[int]) -> int:
        B = 16
        full = (1 << B) - 1
        f = [0] * (1 << B)
        for x in masks:
            f[x] += 1
        S = f[:]
        for b in range(B):
            bit = 1 << b
            for m in range(1 << B):
                if m & bit:
                    S[m] += S[m ^ bit]
        total = 0
        for x in range(1 << B):
            if f[x]:
                total += f[x] * S[full ^ x]
        return (total - f[0]) // 2
''',
    ),
    problem(
        slug="xor-subset-count",
        title="Xor Subset Count",
        difficulty="HARD",
        topics=["bit-manipulation", "math-geometry"],
        tags=["linear-basis", "gaussian-elimination"],
        statement="""
Choose any subset of the entries of `nums` (the empty subset is allowed; entries are distinguished by position, so equal values at different positions give different subsets). The *xor-sum* of a subset is the bitwise XOR of its elements, and the empty subset has xor-sum `0`.

Return how many subsets have xor-sum exactly `target`, modulo `1_000_000_007`.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `0 <= nums[i], target < 2^30`",
        hints=["There are 2^n subsets, so you need to count them without listing them.", "Treat the numbers as vectors over GF(2) and build a linear basis (xor basis).", "If `target` is in the span, every valid subset of the basis vectors can be combined with any subset of the other numbers."],
        editorial="Insert every number into an xor basis (at most 30 vectors, one per leading bit). Let `r` be its rank. If `target` cannot be reduced to 0 by the basis the answer is 0; otherwise exactly `2^(n - r)` subsets reach it. O(30 n).",
        signature=fn("countXorSubsets", [("nums", "int[]"), ("target", "int")], "int"),
        samples=[
            ([[1, 2, 3], 0], "Subsets {} and {1,2,3} both xor to 0."),
            ([[4, 4], 4], "Either 4 alone: 2 subsets."),
        ],
        hidden=lambda rng: [
            [[0], 0],
            [[0], 1],
            [[5], 5],
            [[1, 2, 4, 8], 15],
            [[7, 7, 7, 7], 7],
            [[rng.randint(0, 31) for _ in range(40)], 19],
            [_span_values(rng, 1000, 12), 0],
            [[rng.randint(0, 2**30 - 1) for _ in range(100000)], rng.randint(0, 2**30 - 1)],
            [[1 << rng.randint(0, 29) for _ in range(100000)], 2**30 - 1],
            [[2**30 - 1] * 100000, 0],
        ] + (lambda v: [[v, v[0] ^ v[5] ^ v[77]]])(_span_values(rng, 100000, 25)),
        reference='''
class Solution:
    def countXorSubsets(self, nums: List[int], target: int) -> int:
        MOD = 10**9 + 7
        basis = [0] * 30
        rank = 0
        for x in nums:
            for b in range(29, -1, -1):
                if not (x >> b) & 1:
                    continue
                if basis[b] == 0:
                    basis[b] = x
                    rank += 1
                    break
                x ^= basis[b]
        t = target
        for b in range(29, -1, -1):
            if (t >> b) & 1:
                if basis[b] == 0:
                    return 0
                t ^= basis[b]
        return pow(2, len(nums) - rank, MOD)
''',
    ),
    problem(
        slug="majority-switch-mask",
        title="Majority Switch Mask",
        difficulty="EASY",
        topics=["bit-manipulation"],
        tags=["bit-counting"],
        statement="""
A control panel has 31 switches numbered `0..30`. Each integer in `panels` records which switches are on for one panel: bit `b` is 1 when switch `b` is on.

Build the *quorum mask*: a number whose bit `b` is 1 exactly when at least `k` of the panels have switch `b` on. Return that number.
""",
        constraints="- `1 <= panels.length <= 10^5`\n- `1 <= k <= panels.length`\n- `0 <= panels[i] < 2^31`",
        hints=["Handle every bit position independently.", "Count how many numbers have bit `b` set, then compare the count with `k`."],
        editorial="For each of the 31 bit positions count the panels with that bit set and set the output bit when the count reaches `k`. O(31 n).",
        signature=fn("quorumMask", [("panels", "int[]"), ("k", "int")], "int"),
        samples=[
            ([[5, 3, 6], 2], "Bit 0 is on in 5 and 3, bit 1 in 3 and 6, bit 2 in 5 and 6: mask 7."),
            ([[8, 1], 2], "No switch is on in both panels: 0."),
        ],
        hidden=lambda rng: [
            [[0], 1],
            [[2**31 - 1], 1],
            [[2**31 - 1, 0, 2**31 - 1], 3],
            [[rng.randint(0, 255) for _ in range(30)], 10],
            [[rng.randint(0, 2**31 - 1) for _ in range(1000)], 500],
            [[rng.randint(0, 2**31 - 1) for _ in range(100000)], 50000],
            [[rng.randint(0, 2**31 - 1) for _ in range(100000)], 100000],
            [[rng.randint(0, 2**31 - 1) for _ in range(100000)], 1],
        ],
        reference='''
class Solution:
    def quorumMask(self, panels: List[int], k: int) -> int:
        res = 0
        for b in range(31):
            c = 0
            for x in panels:
                c += (x >> b) & 1
            if c >= k:
                res |= 1 << b
        return res
''',
    ),
    # ------------------------------------------------------------------ math & geometry
    problem(
        slug="gear-alignment-time",
        title="Gear Alignment Time",
        difficulty="EASY",
        topics=["math-geometry"],
        tags=["lcm", "number-theory"],
        statement="""
A machine contains several gears, all marked with a dot at their starting position at time `0`. Gear `i` completes one full turn every `periods[i]` seconds and the dot is back at the start exactly at the multiples of its period.

Return the first positive time at which all the dots are at their starting positions simultaneously. The answer can be enormous, so return it modulo `1_000_000_007`.
""",
        constraints="- `1 <= periods.length <= 10^5`\n- `1 <= periods[i] <= 1000`",
        hints=["The answer is the least common multiple of all periods.", "Duplicate periods do not change the result, so there are few distinct values.", "Keep the exact value (or the largest prime exponents) and reduce modulo only at the end."],
        editorial="Compute the LCM of the distinct periods incrementally with `lcm(a, b) = a / gcd(a, b) * b`; with periods up to 1000 the exact value has at most a few hundred digits, so big integers are fine. Reduce modulo 1e9+7 at the end.",
        signature=fn("alignmentTime", [("periods", "int[]")], "int"),
        samples=[
            ([[4, 6]], "lcm(4, 6) = 12."),
            ([[7]], "A single gear is back at the start after 7 seconds."),
        ],
        hidden=lambda rng: [
            [[1]],
            [[1, 1, 1]],
            [[1000, 999, 998]],
            [list(range(1, 1001))],
            [[rng.randint(1, 20) for _ in range(30)]],
            [[rng.randint(1, 1000) for _ in range(100000)]],
            [[1000] * 100000],
            [[p for p in range(2, 1001) if all(p % q for q in range(2, int(p**0.5) + 1))] * 100],
        ],
        reference='''
class Solution:
    def alignmentTime(self, periods: List[int]) -> int:
        def gcd(a, b):
            while b:
                a, b = b, a % b
            return a
        L = 1
        for p in set(periods):
            L = L // gcd(L, p) * p
        return L % (10**9 + 7)
''',
    ),
    problem(
        slug="polygon-interior-lattice-points",
        title="Polygon Interior Lattice Points",
        difficulty="MEDIUM",
        topics=["math-geometry"],
        tags=["geometry", "picks-theorem", "gcd"],
        statement="""
A fence is a simple polygon (its edges never cross or touch except at shared corners) with integer corner coordinates, listed in order around the boundary, clockwise or counter-clockwise. Consecutive corners are joined by straight edges and the last corner connects back to the first.

A *lattice point* is a point with integer coordinates. Return the number of lattice points that lie strictly inside the polygon (points on the fence do not count). Three consecutive corners may be collinear.
""",
        constraints="- `3 <= vertices.length <= 10^5`\n- `-10^6 <= x, y <= 10^6`\n- The polygon is simple and has positive area.",
        hints=["Enumerating the points inside is impossible: the area can be around 10^12.", "The shoelace formula gives twice the area exactly using integers.", "The number of lattice points on one edge from `(x1,y1)` to `(x2,y2)` (excluding one end) is `gcd(|dx|, |dy|)`. Combine area and boundary count with Pick's theorem."],
        editorial="Shoelace: `2A = |sum(x_i*y_{i+1} - x_{i+1}*y_i)|`. Boundary points `B = sum gcd(|dx|,|dy|)` over the edges. Pick's theorem `A = I + B/2 - 1` gives `I = (2A - B + 2) / 2`. O(n log C).",
        signature=fn("interiorPoints", [("vertices", "int[][]")], "long"),
        samples=[
            ([[[0, 0], [4, 0], [4, 4], [0, 4]]], "A 4 by 4 square has 3 by 3 = 9 interior lattice points."),
            ([[[0, 0], [2, 0], [0, 2]]], "The triangle has area 2 and 6 boundary points, so no interior point."),
        ],
        hidden=lambda rng: [
            [[[0, 0], [1, 0], [0, 1]]],
            [[[0, 0], [10**6, 0], [10**6, 10**6], [0, 10**6]]],
            [[[-10**6, -10**6], [10**6, -10**6], [10**6, 10**6], [-10**6, 10**6]]],
            [[[0, 0], [5, 0], [5, 1], [3, 1], [3, 4], [0, 4]]],
            [[[0, 0], [7, 3], [3, 9]]],
            [[[3, 4], [-2, 7], [-5, -1], [1, -6], [6, -2]]],
            [_star(rng, 8, 30)],
            [_star(rng, 200, 1000)],
            [_star(rng, 5000, 10**6)],
            [_star(rng, 100000, 10**6)],
        ],
        reference='''
class Solution:
    def interiorPoints(self, vertices: List[List[int]]) -> int:
        def gcd(a, b):
            while b:
                a, b = b, a % b
            return a
        n = len(vertices)
        area2 = 0
        boundary = 0
        for i in range(n):
            x1, y1 = vertices[i]
            x2, y2 = vertices[(i + 1) % n]
            area2 += x1 * y2 - x2 * y1
            boundary += gcd(abs(x2 - x1), abs(y2 - y1))
        area2 = abs(area2)
        return (area2 - boundary + 2) // 2
''',
    ),
    problem(
        slug="geometric-chime-sums",
        title="Geometric Chime Sums",
        difficulty="MEDIUM",
        topics=["math-geometry"],
        tags=["modular-arithmetic", "fast-exponentiation"],
        statement="""
A clock tower has several chimes. For chime `q`, the first strike has loudness `1`, and every later strike is `bases[q]` times louder than the previous one, so the loudnesses are `1, b, b^2, b^3, ...`. The chime strikes `counts[q]` times in total.

For every chime `q`, return the total loudness `1 + b + b^2 + ... + b^(counts[q] - 1)` modulo `mods[q]`. The modulus is **not** necessarily prime. Answers are returned in order.
""",
        constraints="- `1 <= bases.length == counts.length == mods.length <= 10^4`\n- `0 <= bases[q] <= 10^9`\n- `1 <= counts[q] <= 10^15`\n- `1 <= mods[q] <= 10^9`",
        hints=["With up to 10^15 strikes you cannot add term by term.", "Division by `b - 1` is unsafe when the modulus is not prime.", "Keep the pair (sum, power) for `k` terms and double: the sum of `2k` terms is `sum_k * (1 + b^k)`."],
        editorial="Maintain `(S_k, P_k)` = (sum of the first k terms, b^k) modulo m. Doubling: `S_{2k} = S_k * (1 + P_k)`, `P_{2k} = P_k^2`. Adding one term: `S_{k+1} = 1 + b * S_k`, `P_{k+1} = P_k * b`. Process the bits of the count from the top. O(log count) per query.",
        signature=fn("chimeSums", [("bases", "int[]"), ("counts", "long[]"), ("mods", "int[]")], "int[]"),
        samples=[
            ([[2], [5], [100]], "1+2+4+8+16 = 31."),
            ([[1, 0], [10, 3], [7, 5]], "Ten ones sum to 10 mod 7 = 3; with base 0 only the first term 1 counts."),
        ],
        hidden=lambda rng: [
            [[0], [1], [1]],
            [[5], [1], [1000]],
            [[3], [4], [1]],
            [[10**9], [10**15], [10**9]],
            [[2, 2, 2], [10**15, 10**15 - 1, 63], [10**9, 999999937, 1000]],
            [[rng.randint(0, 10) for _ in range(50)], [rng.randint(1, 30) for _ in range(50)], [rng.randint(1, 100) for _ in range(50)]],
            [[rng.randint(0, 10**9) for _ in range(10000)], [rng.randint(1, 10**15) for _ in range(10000)], [rng.randint(1, 10**9) for _ in range(10000)]],
            [[1] * 10000, [rng.randint(1, 10**15) for _ in range(10000)], [rng.randint(1, 10**9) for _ in range(10000)]],
            [[rng.randint(0, 10**9) for _ in range(10000)], [10**15] * 10000, [10**9] * 10000],
        ],
        reference='''
class Solution:
    def chimeSums(self, bases: List[int], counts: List[int], mods: List[int]) -> List[int]:
        out = []
        for b, k, m in zip(bases, counts, mods):
            if m == 1:
                out.append(0)
                continue
            b %= m
            s, p = 0, 1 % m
            for bit in bin(k)[2:]:
                s = s * (1 + p) % m
                p = p * p % m
                if bit == "1":
                    s = (1 + b * s) % m
                    p = p * b % m
            out.append(s % m)
        return out
''',
    ),
    problem(
        slug="beacon-walk-counts",
        title="Beacon Walk Counts",
        difficulty="MEDIUM",
        topics=["math-geometry", "graphs"],
        tags=["matrix-exponentiation", "counting-walks"],
        statement="""
A network has `n` beacons. `links[i][j]` is the number of distinct one-way lanes from beacon `i` to beacon `j` (a beacon may link to itself, and `links[i][j]` need not equal `links[j][i]`).

A message starts at beacon `start` and travels along exactly `steps` lanes, one per step, ending at beacon `end`. Two walks are different if they use a different lane at some step. Return the number of such walks modulo `1_000_000_007`. With `steps = 0` the message has not moved.
""",
        constraints="- `1 <= n <= 20`\n- `0 <= links[i][j] <= 3`\n- `0 <= start, end < n`\n- `0 <= steps <= 10^12`",
        hints=["The number of walks of length 1 is the matrix itself.", "Walks of length a+b correspond to the product of the matrices for a and b.", "Raise the matrix to the power `steps` by repeated squaring."],
        editorial="The entry `(i, j)` of `L^k` counts walks of length k from i to j. Compute `L^steps` mod 1e9+7 by binary exponentiation in O(n^3 log steps); `steps = 0` yields the identity.",
        signature=fn("walkCount", [("links", "int[][]"), ("start", "int"), ("end", "int"), ("steps", "long")], "int"),
        samples=[
            ([[[0, 1], [1, 1]], 0, 1, 3], "Walks of length 3 from 0 to 1: 0-1-1-1, 0-1-0-1 and 0 cannot loop, so there are 2."),
            ([[[2]], 0, 0, 4], "One beacon with 2 self lanes: 2^4 = 16 walks."),
        ],
        hidden=lambda rng: [
            [[[0]], 0, 0, 5],
            [[[0]], 0, 0, 0],
            [[[1, 2], [3, 0]], 1, 0, 0],
            [[[1, 1], [1, 0]], 0, 0, 10**12],
            [_lanes(rng, 3, 3), 0, 2, 7],
            [_lanes(rng, 8, 3), 3, 5, 10**6],
            [_lanes(rng, 20, 3), 0, 19, 10**12],
            [_lanes(rng, 20, 1), 7, 7, 10**12 - 1],
            [[[1 if j == (i + 1) % 20 else 0 for j in range(20)] for i in range(20)], 0, 13, 10**12],
        ],
        reference='''
class Solution:
    def walkCount(self, links: List[List[int]], start: int, end: int, steps: int) -> int:
        MOD = 10**9 + 7
        n = len(links)

        def mul(A, B):
            C = [[0] * n for _ in range(n)]
            for i in range(n):
                Ai = A[i]
                Ci = C[i]
                for k in range(n):
                    a = Ai[k]
                    if a:
                        Bk = B[k]
                        for j in range(n):
                            Ci[j] += a * Bk[j]
                for j in range(n):
                    Ci[j] %= MOD
            return C

        result = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
        base = [row[:] for row in links]
        e = steps
        while e:
            if e & 1:
                result = mul(result, base)
            base = mul(base, base)
            e >>= 1
        return result[start][end] % MOD
''',
    ),
    problem(
        slug="exact-gcd-pair-count",
        title="Exact GCD Pair Count",
        difficulty="HARD",
        topics=["math-geometry"],
        tags=["mobius", "number-theory", "counting"],
        statement="""
Given an array `nums` of positive integers and a positive integer `g`, count the index pairs `i < j` for which `gcd(nums[i], nums[j])` equals `g` exactly. Equal values at different indices form different pairs.
""",
        constraints="- `2 <= nums.length <= 10^5`\n- `1 <= nums[i], g <= 2 * 10^5`",
        hints=["Only multiples of `g` can take part, and dividing them by `g` reduces the task to counting coprime pairs.", "Count the pairs where both numbers are divisible by `d` for every `d`; that is easy with a frequency table.", "Inclusion-exclusion over `d` with the Moebius function turns 'divisible by d' counts into 'gcd exactly 1' counts."],
        editorial="Keep numbers divisible by `g` and divide them by `g`; let `cnt[v]` be their frequencies and `M = 200000 // g`. For each `d` let `c_d` be the count of reduced numbers divisible by `d` (harmonic-sum loop). The number of coprime pairs is `sum_d mu(d) * C(c_d, 2)`. O(M log M).",
        signature=fn("countExactGcdPairs", [("nums", "int[]"), ("g", "int")], "long"),
        samples=[
            ([[2, 4, 6, 8], 2], "Pairs with gcd 2: (2,4)? gcd 2; (2,6) 2; (2,8) 2; (4,6) 2; (6,8) 2; (4,8) has gcd 4. So 5."),
            ([[5, 5, 7], 1], "(5,7) twice have gcd 1; (5,5) has gcd 5."),
        ],
        hidden=lambda rng: [
            [[1, 1], 1],
            [[3, 9], 9],
            [[6, 10, 15, 30], 1],
            [[6, 10, 15, 30], 5],
            [[rng.randint(1, 60) for _ in range(40)], 3],
            [[rng.randint(1, 2 * 10**5) for _ in range(1000)], 1],
            [[rng.randint(1, 2 * 10**5) for _ in range(100000)], 1],
            [[rng.randint(1, 2 * 10**5) for _ in range(100000)], 7],
            [[rng.randint(1, 2 * 10**5) for _ in range(100000)], 100000],
            [[rng.randint(1, 100) * 6 for _ in range(100000)], 6],
            [[1] * 100000, 1],
            [[rng.randint(1, 2 * 10**5 // 12) * 12 for _ in range(100000)], 12],
        ],
        reference='''
class Solution:
    def countExactGcdPairs(self, nums: List[int], g: int) -> int:
        M = 200000 // g
        cnt = [0] * (M + 1)
        for x in nums:
            if x % g == 0:
                cnt[x // g] += 1
        mu = [1] * (M + 1)
        is_comp = [False] * (M + 1)
        for p in range(2, M + 1):
            if not is_comp[p]:
                for q in range(p, M + 1, p):
                    if q > p:
                        is_comp[q] = True
                    mu[q] = -mu[q]
                pp = p * p
                for q in range(pp, M + 1, pp):
                    mu[q] = 0
        total = 0
        for d in range(1, M + 1):
            if mu[d]:
                c = sum(cnt[d::d])
                total += mu[d] * (c * (c - 1) // 2)
        return total
''',
    ),
]
