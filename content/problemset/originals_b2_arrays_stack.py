"""
CodeForge originals, batch 2: arrays/hashing, two pointers, sliding window and stack.
"""
from cf import problem, fn


# ---------------------------------------------------------------------------
# generators
# ---------------------------------------------------------------------------
def _ri(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def _runs(rng, n, vmax, maxrun):
    out, prev = [], 0
    while len(out) < n:
        v = rng.randint(1, vmax)
        if v == prev:
            v = v % vmax + 1
        prev = v
        out.extend([v] * rng.randint(1, maxrun))
    return out[:n]


def _staircase_runs(k):
    out, v = [], 0
    for ln in range(1, k + 1):
        v += 1
        out.extend([v] * ln)
    return out


def _tally(rng, n, x, y, px, py):
    out = []
    for _ in range(n):
        r = rng.random()
        if r < px:
            out.append(x)
        elif r < px + py:
            out.append(y)
        else:
            out.append(rng.randint(1, 10**9))
    return out


def _sorted_ints(rng, n, lo, hi):
    return sorted(rng.randint(lo, hi) for _ in range(n))


def _circle(rng, n, circ):
    return sorted(rng.sample(range(circ), n))


def _undo_log(rng, n, p_undo, p_redo):
    vocab = ["ant", "bee", "cat", "dog", "eel", "fox"]
    out = []
    for _ in range(n):
        r = rng.random()
        if r < p_undo:
            out.append("UNDO")
        elif r < p_undo + p_redo:
            out.append("REDO")
        else:
            out.append(rng.choice(vocab))
    return out


def _balanced(rng, n, p_open=0.5):
    kinds = ["()", "[]", "{}"]
    stack, out = [], []
    for i in range(n):
        remaining = n - i
        if len(stack) == remaining:
            do_open = False
        elif not stack:
            do_open = True
        else:
            do_open = rng.random() < p_open
        if do_open:
            k = rng.choice(kinds)
            stack.append(k[1])
            out.append(k[0])
        else:
            out.append(stack.pop())
    return out


def _corrupt(rng, chars, flips):
    chars = list(chars)
    for _ in range(flips):
        chars[rng.randrange(len(chars))] = rng.choice("()[]{}")
    return "".join(chars)


# ---------------------------------------------------------------------------
PROBLEMS = [
    # ------------------------------------------------------------------ arrays / hashing
    problem(
        slug="streak-length-variety",
        title="Streak Length Variety",
        difficulty="EASY",
        topics=["arrays-hashing"],
        tags=["hash-set", "runs"],
        statement="""
A game logs which team scored each point in `scorers`. A **streak** is a maximal block of consecutive entries with the same team id. For example, `[7, 7, 3, 7]` has three streaks, of lengths 2, 1 and 1.

Return how many *different* streak lengths occur in the log.
""",
        constraints="- `1 <= scorers.length <= 10^5`\n- `1 <= scorers[i] <= 10^9`",
        hints=["First split the array into streaks and record each streak's length.", "A set of lengths removes the duplicates for you."],
        editorial="Scan once, extending the current run while the value stays the same; when it changes, insert the finished run length into a hash set. Do not forget the last run. The answer is the set size. O(n) time.",
        signature=fn("streakLengthVariety", [("scorers", "int[]")], "int"),
        samples=[
            ([[1, 1, 2, 2, 2, 1, 3, 3]], "Streak lengths are 2, 3, 1, 2, so the distinct lengths are 1, 2 and 3."),
            ([[5, 5, 5, 5]], "One streak of length 4."),
        ],
        hidden=lambda rng: [
            [[9]],
            [[1, 2, 1, 2, 1, 2]],
            [[4, 4, 4, 4, 4, 4, 4]],
            [_runs(rng, 40, 3, 4)],
            [_runs(rng, 500, 1000, 20)],
            [_staircase_runs(440)],
            [_runs(rng, 100000, 10**9, 300)],
            [_ri(rng, 100000, 1, 3)],
            [[7] * 100000],
        ],
        reference='''
class Solution:
    def streakLengthVariety(self, scorers: List[int]) -> int:
        lengths = set()
        run = 1
        for i in range(1, len(scorers)):
            if scorers[i] == scorers[i - 1]:
                run += 1
            else:
                lengths.add(run)
                run = 1
        lengths.add(run)
        return len(lengths)
''',
    ),
    problem(
        slug="rival-tally-subarrays",
        title="Rival Tally Subarrays",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["prefix-sum", "hash-map", "counting"],
        statement="""
Two rival mascots, with ids `x` and `y` (`x != y`), appear in a stream of crowd cheers `cheers`. A contiguous, non-empty stretch of the stream is **fair** if mascot `x` is cheered exactly as many times as mascot `y` inside it. A stretch where neither of them is cheered is also fair (0 = 0).

Return the number of fair stretches. Stretches are distinguished by their start and end positions.
""",
        constraints="- `1 <= cheers.length <= 2 * 10^5`\n- `1 <= cheers[i], x, y <= 10^9`, `x != y`",
        hints=["Checking every stretch directly is quadratic.", "Walk through the array keeping `balance = (#x so far) - (#y so far)`. A stretch is fair exactly when the balance before it equals the balance after it.", "Count, for each balance value, how many earlier positions (including the empty prefix) had it."],
        editorial="Let `P[i]` be the balance after the first `i` cheers (+1 for x, -1 for y). Stretch `(l, r]` is fair iff `P[l] == P[r]`. Keep a hash map of how many prefixes have each balance value; at every new prefix add the map's count for its balance to the answer, then increment. The answer can reach about 2*10^10, so use 64-bit integers. O(n).",
        signature=fn("countFairStretches", [("cheers", "int[]"), ("x", "int"), ("y", "int")], "long"),
        samples=[
            ([[1, 2, 3, 1, 2], 1, 2], "Fair stretches: [3], [1,2] (twice), [1,2,3], [2,3,1], [3,1,2] and the whole array: 7."),
            ([[4, 4, 4], 3, 5], "Neither mascot appears, so all 6 stretches are fair."),
        ],
        hidden=lambda rng: [
            [[1], 1, 2],
            [[2], 1, 2],
            [[1, 2], 2, 1],
            [_tally(rng, 30, 5, 8, 0.3, 0.3), 5, 8],
            [_tally(rng, 300, 1, 2, 0.45, 0.45), 1, 2],
            [_tally(rng, 2000, 1000000000, 7, 0.1, 0.1), 7, 1000000000],
            [[3] * 200000, 1, 2],
            [([1, 2] * 100000), 1, 2],
            [_tally(rng, 200000, 11, 22, 0.49, 0.49), 11, 22],
            [_tally(rng, 200000, 11, 22, 0.05, 0.4), 11, 22],
        ],
        time_limit_ms=3000,
        reference='''
class Solution:
    def countFairStretches(self, cheers: List[int], x: int, y: int) -> int:
        seen = {0: 1}
        bal = 0
        total = 0
        for c in cheers:
            if c == x:
                bal += 1
            elif c == y:
                bal -= 1
            k = seen.get(bal, 0)
            total += k
            seen[bal] = k + 1
        return total
''',
    ),
    problem(
        slug="nested-difference-quadruples",
        title="Nested Difference Quadruples",
        difficulty="HARD",
        topics=["arrays-hashing"],
        tags=["hash-map", "counting", "pairs"],
        statement="""
A jeweller lays out `n` gems in a row; gem `i` has weight `weights[i]`. A **nested quadruple** is a choice of four positions `i < j < k < l` such that the outer pair and the inner pair weigh the same:

`weights[i] + weights[l] == weights[j] + weights[k]`

Return the number of nested quadruples.
""",
        constraints="- `4 <= weights.length <= 2000`\n- `-5 * 10^8 <= weights[i] <= 5 * 10^8`",
        hints=["Rewrite the condition as `weights[i] - weights[j] == weights[k] - weights[l]`: one pair on the left, one on the right, and the left pair must end before the right pair starts (`j < k`).", "Sweep `k` from left to right. Before using `k` as the start of a right pair, insert into a hash map every left pair whose second index is `k - 1`.", "For each `l > k`, add the number of stored left pairs whose difference equals `weights[k] - weights[l]`. Total work O(n^2)."],
        editorial="Equivalent form: `a[i]-a[j] == a[k]-a[l]` with `i<j<k<l`. Maintain a counter `C` of differences `a[i]-a[j]` over all pairs with `j < k`. Moving from `k-1` to `k` adds only the pairs whose right end is `k-1` (O(n) new pairs). Then every pair `(k, l)` with `l > k` contributes `C[a[k]-a[l]]`. Each pair of positions is inserted once and queried once, so the total is O(n^2) time with O(n^2) memory in the worst case. The count can reach C(2000,4) ~ 6.6*10^11, so use 64-bit integers.",
        signature=fn("countNestedQuadruples", [("weights", "int[]")], "long"),
        samples=[
            ([[1, 2, 3, 4, 5]], "Valid choices: (1,2,3,4) since 1+4=2+3, (1,2,4,5) since 1+5=2+4, and (2,3,4,5) since 2+5=3+4: 3 in total."),
            ([[2, 2, 2, 2, 2]], "Every one of the C(5,4) = 5 choices works."),
        ],
        hidden=lambda rng: [
            [[1, 1, 1, 1]],
            [[1, 2, 3, 5]],
            [_ri(rng, 12, -3, 3)],
            [_ri(rng, 60, -20, 20)],
            [_ri(rng, 400, -10**6, 10**6)],
            [list(range(2000))],
            [[7] * 2000],
            [_ri(rng, 2000, 0, 300)],
            [_ri(rng, 2000, -5 * 10**8, 5 * 10**8)],
            [[(-1) ** i * (i % 50) for i in range(2000)]],
        ],
        time_limit_ms=8000,
        reference='''
class Solution:
    def countNestedQuadruples(self, weights: List[int]) -> int:
        a = weights
        n = len(a)
        cnt = {}
        total = 0
        get = cnt.get
        for k in range(2, n - 1):
            j = k - 1
            aj = a[j]
            for i in range(j):
                d = a[i] - aj
                cnt[d] = get(d, 0) + 1
            ak = a[k]
            for l in range(k + 1, n):
                total += get(ak - a[l], 0)
        return total
''',
    ),
    # ------------------------------------------------------------------ two pointers
    problem(
        slug="exclusive-sorted-values",
        title="Exclusive Sorted Values",
        difficulty="EASY",
        topics=["two-pointers"],
        tags=["sorted-arrays", "merge"],
        statement="""
Two clubs each keep their members' ages in a sorted list (`first` and `second`, non-decreasing, duplicates allowed, possibly empty).

Return how many *distinct* ages appear in exactly one of the two lists.
""",
        constraints="- `0 <= first.length, second.length <= 10^5`\n- `-10^9 <= first[i], second[i] <= 10^9`\n- Both arrays are sorted in non-decreasing order.",
        hints=["Walk one pointer through each array, always advancing the one that points to the smaller value.", "When the two values are equal, skip every copy of that value in both arrays; otherwise skip every copy of the smaller one and count it."],
        editorial="Merge-style walk with pointers `i` and `j`. If `first[i] < second[j]`, that value is exclusive: count it and skip all its copies in `first`. Symmetrically for `second`. If equal, skip all copies on both sides without counting. When one array ends, each remaining distinct value in the other is exclusive. O(n + m).",
        signature=fn("exclusiveValueCount", [("first", "int[]"), ("second", "int[]")], "int"),
        samples=[
            ([[1, 2, 2, 4, 7], [2, 3, 4, 4, 9]], "Only in first: 1, 7. Only in second: 3, 9. Values 2 and 4 are shared, so the answer is 4."),
            ([[], [5, 5]], "The single value 5 appears only in the second list."),
        ],
        hidden=lambda rng: [
            [[], []],
            [[3], [3]],
            [[1, 1, 1], [2, 2]],
            [_sorted_ints(rng, 30, -10, 10), _sorted_ints(rng, 25, -10, 10)],
            [_sorted_ints(rng, 1000, -500, 500), _sorted_ints(rng, 1000, -500, 500)],
            [list(range(100000)), list(range(50000, 150000))],
            [_sorted_ints(rng, 100000, -10**9, 10**9), _sorted_ints(rng, 100000, -10**9, 10**9)],
            [[4] * 100000, [4] * 100000],
            [_sorted_ints(rng, 100000, -50, 50), []],
        ],
        reference='''
class Solution:
    def exclusiveValueCount(self, first: List[int], second: List[int]) -> int:
        i = j = 0
        n, m = len(first), len(second)
        count = 0
        while i < n and j < m:
            a, b = first[i], second[j]
            if a < b:
                count += 1
                while i < n and first[i] == a:
                    i += 1
            elif b < a:
                count += 1
                while j < m and second[j] == b:
                    j += 1
            else:
                while i < n and first[i] == a:
                    i += 1
                while j < m and second[j] == a:
                    j += 1
        while i < n:
            v = first[i]
            count += 1
            while i < n and first[i] == v:
                i += 1
        while j < m:
            v = second[j]
            count += 1
            while j < m and second[j] == v:
                j += 1
        return count
''',
    ),
    problem(
        slug="sum-capped-gap-pairs",
        title="Sum-Capped Gap Pairs",
        difficulty="MEDIUM",
        topics=["two-pointers"],
        tags=["sorted-array", "pair-counting"],
        statement="""
A coach has a squad whose heights are given in non-decreasing order in `heights`. To form a training pair she wants two different players whose heights **differ by at least `gap`** (so the pair is a real mismatch) but whose **combined height is at most `cap`** (so they fit under a low beam).

Return the number of unordered pairs of players that satisfy both rules. Two players with equal height never qualify because `gap >= 1`.
""",
        constraints="- `1 <= heights.length <= 2 * 10^5`\n- `-4 * 10^8 <= heights[i] <= 4 * 10^8`, sorted non-decreasing\n- `-10^9 <= cap <= 10^9`\n- `1 <= gap <= 10^9`",
        hints=["Fix the taller player `j`. The shorter partner must satisfy both `h <= cap - heights[j]` and `h <= heights[j] - gap`.", "Both conditions are upper bounds, so the valid partners are a prefix of the array whose length depends on `min(cap - heights[j], heights[j] - gap)`.", "That limit first rises and then falls as `j` grows, so a pointer cannot simply move one way, but each prefix boundary can be found by binary search or by two monotone pointers on the two phases."],
        editorial="For a pair of positions with different heights the shorter one automatically comes first, so count for each `j` the number of indices `i` with `heights[i] <= min(cap - heights[j], heights[j] - gap)`. Because the array is sorted, that is `bisect_right(heights, limit)` (every such `i` has a strictly smaller height, hence `i < j`). Summing gives the answer in O(n log n); the limit is a concave-down function of the value so two moving pointers also achieve O(n). Use 64-bit counts.",
        signature=fn("countGapPairs", [("heights", "int[]"), ("cap", "int"), ("gap", "int")], "long"),
        samples=[
            ([[1, 2, 4, 5, 7], 9, 2], "Valid pairs: (1,4), (1,5), (1,7), (2,4), (2,5), (2,7). (4,7) and (5,7) exceed the cap; (1,2) and (4,5) are too close."),
            ([[3, 3, 3], 100, 1], "All heights are equal, so no pair has a gap of 1."),
        ],
        hidden=lambda rng: [
            [[5], 10, 1],
            [[1, 10], 11, 9],
            [[1, 10], 10, 9],
            [_sorted_ints(rng, 20, -10, 10), 5, 3],
            [_sorted_ints(rng, 300, -1000, 1000), 0, 50],
            [_sorted_ints(rng, 3000, -10**6, 10**6), 300000, 1000],
            [list(range(-100000, 100000)), 0, 7],
            [_sorted_ints(rng, 150000, -4 * 10**8, 4 * 10**8), 10**9, 1],
            [_sorted_ints(rng, 100000, -4 * 10**8, 4 * 10**8), -10**8, 12345],
            [[2] * 200000, 10**9, 1],
        ],
        reference='''
from bisect import bisect_right

class Solution:
    def countGapPairs(self, heights: List[int], cap: int, gap: int) -> int:
        total = 0
        for h in heights:
            limit = min(cap - h, h - gap)
            total += bisect_right(heights, limit)
        return total
''',
    ),
    problem(
        slug="arc-trio-count",
        title="Arc Trio Count",
        difficulty="MEDIUM",
        topics=["two-pointers"],
        tags=["circular", "counting", "sorted-array"],
        statement="""
Lighthouses stand on a circular coast of length `circumference`. Lighthouse `i` is at distance `positions[i]` from the harbour, measured clockwise; positions are distinct, lie in `[0, circumference)` and are given in increasing order.

A ship's lamp sweeps an arc of length `span` (clockwise). A set of three lighthouses is **coverable** if some arc of length `span` contains all three (the arc's ends are included). It is guaranteed that `2 * span < circumference`.

Return the number of coverable triples of lighthouses.
""",
        constraints="- `3 <= positions.length <= 2 * 10^5`\n- `1 <= circumference <= 10^9`\n- `1 <= span` and `2 * span < circumference`\n- `positions` is strictly increasing with `0 <= positions[i] < circumference`",
        hints=["For a coverable triple, exactly one of its lighthouses is the *first* one clockwise (the other two lie within `span` clockwise of it). Why is it unique? Because `2 * span < circumference`.", "For each lighthouse count `c`, the number of other lighthouses within `span` clockwise of it, and add `c * (c - 1) / 2`.", "To handle wrap-around, imagine the array repeated once with `circumference` added; then `c` is found with a moving right pointer."],
        editorial="Every coverable triple has a unique first lighthouse `a` such that the other two are within clockwise distance `span` of `a` (two different candidates would need `span + span >= circumference`). So the answer is the sum over `a` of C(c_a, 2), where `c_a` is the number of lighthouses at clockwise distance in `(0, span]`. Duplicating the array with `+circumference` turns this into a sliding window with a monotone right pointer: O(n). The sum is at most C(n,3) ~ 1.3*10^15, which fits in 64 bits.",
        signature=fn("countArcTrios", [("positions", "int[]"), ("circumference", "int"), ("span", "int")], "long"),
        samples=[
            ([[0, 2, 3, 9], 12, 4], "Only {0, 2, 3} fits in an arc of length 4. Point 9 reaches 0 (distance 3) but not 2 (distance 5)."),
            ([[1, 3, 5, 7, 9, 11], 12, 5], "From each lighthouse the next two clockwise (at distance 2 and 4) fit, giving 1 triple per starting point: 6 in total."),
        ],
        hidden=lambda rng: [
            [[0, 1, 2], 10, 2],
            [[0, 1, 2], 10, 1],
            [[0, 4, 8], 12, 5],
            [_circle(rng, 15, 40), 40, 12],
            [_circle(rng, 200, 1000), 1000, 400],
            [_circle(rng, 5000, 10**6), 10**6, 1000],
            [list(range(150000)), 10**9, 4 * 10**8],
            [_circle(rng, 200000, 10**9), 10**9, 499999999],
            [_circle(rng, 100000, 10**9), 10**9, 1000],
            [list(range(100000)), 200000, 99999],
        ],
        reference='''
class Solution:
    def countArcTrios(self, positions: List[int], circumference: int, span: int) -> int:
        n = len(positions)
        ext = positions + [p + circumference for p in positions]
        r = 0
        total = 0
        for i in range(n):
            if r < i:
                r = i
            while r + 1 < i + n and ext[r + 1] - ext[i] <= span:
                r += 1
            c = r - i
            total += c * (c - 1) // 2
        return total
''',
    ),
    # ------------------------------------------------------------------ sliding window
    problem(
        slug="double-tag-shortest-window",
        title="Double Tag Shortest Window",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["two-pointers", "frequency-map"],
        statement="""
A photo archive lists the tag attached to each consecutive photo in `tags`. A curator wants a **highlight reel**: a contiguous run of photos in which at least `m` different tags each appear **two or more times**.

Return the length of the shortest highlight reel, or `-1` if none exists.
""",
        constraints="- `1 <= tags.length <= 2 * 10^5`\n- `1 <= tags[i] <= 10^9`\n- `1 <= m <= tags.length`",
        hints=["If a window already qualifies, every larger window containing it qualifies too, so the right end only ever needs to move forward.", "Maintain a count per tag and the number of tags whose count is at least 2.", "After extending the right end, shrink from the left while the window still qualifies, recording the length."],
        editorial="Classic two-pointer window with a frequency map and a counter `good` = number of tags with frequency >= 2. Extend the right end; when `good >= m`, advance the left end while `good` stays >= m, updating the minimum length; adjust `good` whenever a count crosses between 1 and 2. Each index is added and removed at most once: O(n).",
        signature=fn("shortestHighlightReel", [("tags", "int[]"), ("m", "int")], "int"),
        samples=[
            ([[4, 1, 4, 2, 2, 1, 3], 2], "The window [4,1,4,2,2] has tags 4 and 2 twice each (length 5); no window of length 4 has two such tags."),
            ([[7, 7, 7], 2], "Only one tag exists, so two doubled tags are impossible."),
        ],
        hidden=lambda rng: [
            [[1], 1],
            [[5, 5], 1],
            [[1, 2, 3, 4], 1],
            [_ri(rng, 30, 1, 6), 2],
            [_ri(rng, 300, 1, 40), 3],
            [_ri(rng, 3000, 1, 1000), 5],
            [_ri(rng, 200000, 1, 100000), 400],
            [_ri(rng, 200000, 1, 100000), 5000],
            [list(range(1, 60001)) + list(range(1, 60001)), 60000],
            [_ri(rng, 100000, 1, 10**9), 1],
        ],
        reference='''
class Solution:
    def shortestHighlightReel(self, tags: List[int], m: int) -> int:
        cnt = {}
        good = 0
        left = 0
        best = -1
        for right, t in enumerate(tags):
            c = cnt.get(t, 0) + 1
            cnt[t] = c
            if c == 2:
                good += 1
            while good >= m:
                length = right - left + 1
                if best == -1 or length < best:
                    best = length
                u = tags[left]
                if cnt[u] == 2:
                    good -= 1
                cnt[u] -= 1
                left += 1
        return best
''',
    ),
    problem(
        slug="repeat-allowance-stretch",
        title="Repeat Allowance Stretch",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["two-pointers", "frequency-map"],
        statement="""
A weather station records a coded reading each hour in `readings`. In any stretch of consecutive hours, count the **extra copies**: the stretch length minus the number of distinct codes in it (so a stretch `[3, 3, 3, 5]` has 4 - 2 = 2 extra copies).

Return the length of the longest stretch that has **at most `allowance`** extra copies.
""",
        constraints="- `1 <= readings.length <= 2 * 10^5`\n- `1 <= readings[i] <= 10^9`\n- `0 <= allowance <= readings.length`",
        hints=["Taking a sub-stretch of a valid stretch never increases the number of extra copies.", "Keep counts per code. Adding a reading whose code is already inside adds one extra copy; removing a reading whose code still has another copy inside removes one.", "Grow the right end; while the extras exceed the allowance, shrink the left end."],
        editorial="Extras = (number of elements in the window) - (distinct codes). Maintain a frequency map and the current extras: adding an element with existing count >= 1 increases extras by 1; removing an element whose count stays >= 1 afterwards decreases extras by 1. Because validity is monotone under shrinking, the standard expand/shrink window finds the maximum length in O(n).",
        signature=fn("longestStretch", [("readings", "int[]"), ("allowance", "int")], "int"),
        samples=[
            ([[3, 1, 3, 2, 1, 4], 1], "The stretch [1,3,2,1,4] has 5 elements and 4 distinct codes: one extra copy. The whole array has two extras."),
            ([[6, 6, 6, 6], 2], "Three copies of 6 give 2 extra copies; four give 3."),
        ],
        hidden=lambda rng: [
            [[8], 0],
            [[1, 2, 3, 4], 0],
            [[2, 2, 2, 2, 2], 0],
            [_ri(rng, 30, 1, 5), 2],
            [_ri(rng, 400, 1, 30), 10],
            [_ri(rng, 3000, 1, 2000), 100],
            [_ri(rng, 200000, 1, 1000), 0],
            [_ri(rng, 200000, 1, 100000), 5000],
            [_ri(rng, 200000, 1, 10), 150000],
            [_ri(rng, 100000, 1, 10**9), 3],
        ],
        reference='''
class Solution:
    def longestStretch(self, readings: List[int], allowance: int) -> int:
        cnt = {}
        extras = 0
        left = 0
        best = 0
        for right, v in enumerate(readings):
            c = cnt.get(v, 0)
            if c >= 1:
                extras += 1
            cnt[v] = c + 1
            while extras > allowance:
                u = readings[left]
                cnt[u] -= 1
                if cnt[u] >= 1:
                    extras -= 1
                left += 1
            if right - left + 1 > best:
                best = right - left + 1
        return best
''',
    ),
    problem(
        slug="rolling-bottom-sums",
        title="Rolling Bottom Sums",
        difficulty="HARD",
        topics=["sliding-window", "heap"],
        tags=["order-statistics", "fenwick-tree", "fixed-window"],
        statement="""
A quality inspector scores `nums[i]` for the i-th item on a conveyor belt. Every time a window of `k` consecutive items passes by, the inspector adds up the scores of the `t` **lowest-scoring** items in that window (equal scores are interchangeable, only the values matter).

Return an array with one entry per window, from left to right: the sum of the `t` smallest scores of that window. There are `nums.length - k + 1` windows.
""",
        constraints="- `1 <= t <= k <= nums.length <= 5 * 10^4`\n- `-10^9 <= nums[i] <= 10^9`",
        hints=["Sorting every window costs about k log k each, which is too slow when k is large.", "Keep a structure over the *values* that supports insert, delete and 'sum of the t smallest'.", "Compress the values to ranks and use two Fenwick trees (counts and sums); find the t-th smallest rank by binary descent, then correct for ties at the boundary."],
        editorial="Compress all values to ranks 1..D. Maintain two Fenwick trees over ranks: `cnt` (how many window elements have that rank) and `sm` (their total value). To get the sum of the `t` smallest, descend the count tree to find the largest prefix of ranks holding at most `t` elements, take its value sum from `sm`, then add `(t - prefixCount)` copies of the next distinct value (the tie at the boundary). Each slide does one removal, one insertion and one descent: O(n log n).",
        signature=fn("rollingBottomSums", [("nums", "int[]"), ("k", "int"), ("t", "int")], "long[]"),
        samples=[
            ([[5, 1, 4, 2, 3], 3, 2], "Windows [5,1,4], [1,4,2], [4,2,3]; the two lowest scores sum to 1+4=5, 1+2=3 and 2+3=5."),
            ([[2, 2, 2], 2, 2], "Each window is [2,2], the two lowest sum to 4."),
        ],
        hidden=lambda rng: [
            [[7], 1, 1],
            [[3, -3, 3, -3], 4, 2],
            [[9, 8, 7, 6, 5, 4], 3, 1],
            [_ri(rng, 40, -5, 5), 7, 3],
            [_ri(rng, 400, -10**9, 10**9), 50, 20],
            [_ri(rng, 3000, -20, 20), 1000, 999],
            [_ri(rng, 50000, -10**9, 10**9), 25000, 12000],
            [_ri(rng, 50000, -10**9, 10**9), 1000, 1],
            [_ri(rng, 50000, 0, 3), 30000, 30000],
            [_ri(rng, 50000, -10**9, 10**9), 50000, 25000],
            [sorted(_ri(rng, 50000, -10**9, 10**9)), 20000, 7000],
        ],
        time_limit_ms=8000,
        reference='''
class Solution:
    def rollingBottomSums(self, nums: List[int], k: int, t: int) -> List[int]:
        vals = sorted(set(nums))
        rank = {v: i + 1 for i, v in enumerate(vals)}
        d = len(vals)
        cnt = [0] * (d + 1)
        sm = [0] * (d + 1)
        top = 1
        while top * 2 <= d:
            top *= 2

        def update(pos, dc, dv):
            while pos <= d:
                cnt[pos] += dc
                sm[pos] += dv
                pos += pos & -pos

        def bottom():
            pos = 0
            taken = 0
            total = 0
            step = top
            while step:
                nxt = pos + step
                if nxt <= d and taken + cnt[nxt] <= t:
                    pos = nxt
                    taken += cnt[nxt]
                    total += sm[nxt]
                step >>= 1
            if taken < t:
                total += (t - taken) * vals[pos]
            return total

        out = []
        for i, v in enumerate(nums):
            update(rank[v], 1, v)
            if i >= k:
                u = nums[i - k]
                update(rank[u], -1, -u)
            if i >= k - 1:
                out.append(bottom())
        return out
''',
    ),
    # ------------------------------------------------------------------ stack
    problem(
        slug="undo-redo-word-log",
        title="Undo Redo Word Log",
        difficulty="EASY",
        topics=["stack"],
        tags=["simulation", "two-stacks"],
        statement="""
A tiny editor keeps a document as a list of words. It replays a log of `events`. Each event is one of:

- a lowercase word: it is appended to the end of the document, and the redo history is cleared;
- `"UNDO"`: removes the last word of the document and remembers it for redo (ignored if the document is empty);
- `"REDO"`: puts back the word removed by the most recent not-yet-redone `UNDO` (ignored if there is nothing to redo).

Return the final document as a list of words.
""",
        constraints="- `1 <= events.length <= 10^5`\n- Every event is `\"UNDO\"`, `\"REDO\"`, or a word of 1 to 8 lowercase letters.",
        hints=["Use one stack for the document and a second stack for the undone words.", "Typing a new word must empty the redo stack."],
        editorial="Two stacks. Typing pushes onto `doc` and clears `redo`. UNDO pops `doc` (if non-empty) and pushes onto `redo`. REDO pops `redo` (if non-empty) and pushes back onto `doc`. After replaying all events, `doc` is the answer. O(n).",
        signature=fn("replayLog", [("events", "string[]")], "string[]"),
        samples=[
            ([["a", "b", "UNDO", "c", "UNDO", "UNDO", "REDO"]], "After 'a','b': [a,b]. UNDO: [a]. 'c' clears redo: [a,c]. UNDO: [a]. UNDO: []. REDO restores the most recent undone word, 'a'."),
            ([["REDO", "x", "UNDO", "UNDO", "REDO", "REDO"]], "The first REDO and the second UNDO are ignored; the redo history holds only 'x' which is restored once."),
        ],
        hidden=lambda rng: [
            [["UNDO"]],
            [["go"]],
            [["a", "UNDO", "REDO", "REDO", "UNDO", "UNDO", "UNDO"]],
            [_undo_log(rng, 30, 0.3, 0.3)],
            [_undo_log(rng, 500, 0.25, 0.25)],
            [_undo_log(rng, 5000, 0.4, 0.2)],
            [_undo_log(rng, 100000, 0.2, 0.1)],
            [_undo_log(rng, 100000, 0.45, 0.45)],
            [["ant"] * 100000],
        ],
        reference='''
class Solution:
    def replayLog(self, events: List[str]) -> List[str]:
        doc = []
        redo = []
        for e in events:
            if e == "UNDO":
                if doc:
                    redo.append(doc.pop())
            elif e == "REDO":
                if redo:
                    doc.append(redo.pop())
            else:
                doc.append(e)
                redo.clear()
        return doc
''',
    ),
    problem(
        slug="record-high-subarray-total",
        title="Record High Subarray Total",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["monotonic-stack", "contribution-counting"],
        statement="""
Daily sales are listed in `sales`. For any contiguous period of days, a day is a **record day** of that period if its sales are *strictly greater* than every earlier day in the same period (the first day of a period is always a record day).

Over all `n * (n + 1) / 2` contiguous periods, add up the number of record days in each period. Return that total.
""",
        constraints="- `1 <= sales.length <= 2 * 10^5`\n- `1 <= sales[i] <= 10^9`",
        hints=["Look at one day `j` at a time: in how many periods is it a record day?", "Day `j` is a record in period `[l, r]` iff `l <= j <= r` and no day in `[l, j-1]` has sales `>= sales[j]`.", "Find, with a monotonic stack, the nearest earlier day `p` with sales `>= sales[j]`. Then `l` can be any of `j - p` values and `r` any of `n - j` values."],
        editorial="Contribution counting. For each `j`, let `p` be the index of the nearest earlier day with `sales[p] >= sales[j]` (or -1). The periods in which `j` is a record are exactly those with `p < l <= j <= r`, i.e. `(j - p) * (n - j)` of them. A monotonic stack (kept strictly decreasing after popping all values `< sales[j]`) yields `p` for every `j` in O(n). The total reaches about 1.3*10^15, so use 64-bit integers.",
        signature=fn("totalRecordDays", [("sales", "int[]")], "long"),
        samples=[
            ([[2, 1, 3]], "Periods: [2]:1, [1]:1, [3]:1, [2,1]:1, [1,3]:2, [2,1,3]:2, total 8."),
            ([[4, 4]], "[4]:1, [4]:1, [4,4]:1 (the second 4 is not strictly greater), total 3."),
        ],
        hidden=lambda rng: [
            [[5]],
            [[1, 2, 3, 4, 5]],
            [[5, 4, 3, 2, 1]],
            [[3, 3, 3, 3, 3, 3]],
            [_ri(rng, 40, 1, 6)],
            [_ri(rng, 1000, 1, 10**9)],
            [list(range(1, 100001))],
            [list(range(100000, 0, -1))],
            [_ri(rng, 200000, 1, 10**9)],
            [_ri(rng, 200000, 1, 5)],
        ],
        reference='''
class Solution:
    def totalRecordDays(self, sales: List[int]) -> int:
        n = len(sales)
        stack = []
        total = 0
        for j, v in enumerate(sales):
            while stack and sales[stack[-1]] < v:
                stack.pop()
            p = stack[-1] if stack else -1
            total += (j - p) * (n - j)
            stack.append(j)
        return total
''',
    ),
    problem(
        slug="bracket-slice-census",
        title="Bracket Slice Census",
        difficulty="HARD",
        topics=["stack", "dynamic-programming"],
        tags=["brackets", "counting", "substrings"],
        statement="""
A string `s` is made only of the characters `(`, `)`, `[`, `]`, `{` and `}`. It is not necessarily well formed.

A **balanced slice** is a non-empty contiguous piece of `s` that is a correctly nested bracket sequence: it can be reduced to nothing by repeatedly deleting an adjacent matching pair `()`, `[]` or `{}`. Slices are distinguished by their start and end positions, so identical text at different places counts separately.

Return the number of balanced slices of `s`.
""",
        constraints="- `1 <= s.length <= 2 * 10^5`\n- `s` contains only `()[]{}` characters.",
        hints=["Checking each of the O(n^2) slices with a stack is too slow.", "Let `ways[i]` be the number of balanced slices that end exactly at position `i`.", "When `s[i]` closes the bracket opened at `j` (found with a stack), every balanced slice ending at `j - 1` can be glued in front: `ways[i] = ways[j-1] + 1`. A closer that fails to match breaks every slice through it, so the stack can be cleared."],
        editorial="Scan with a stack of indices of unmatched openers. If `s[i]` is an opener, push `i` and set `ways[i] = 0`. If it is a closer matching the opener on top (index `j`), pop and set `ways[i] = ways[j-1] + 1` (the pair itself, plus each balanced slice ending just before `j` extended by this pair); with `ways[-1] = 0`. If it is a closer that does not match, or the stack is empty, no balanced slice can cross this position: clear the stack and set `ways[i] = 0`. The answer is the sum of `ways`. O(n) time; the sum can reach ~5*10^9 so use 64-bit integers.",
        signature=fn("countBalancedSlices", [("s", "string")], "long"),
        samples=[
            (["(())()"], "Balanced slices: the inner `()`, the whole `(())`, the last `()` and the whole string `(())()`: 4."),
            (["[(])"], "No two neighbouring brackets match and nothing can be reduced, so the answer is 0."),
        ],
        hidden=lambda rng: [
            ["("],
            ["()"],
            ["([]){}("],
            ["(()))(()"],
            ["".join(_balanced(rng, 30))],
            [_corrupt(rng, _balanced(rng, 400), 5)],
            [_corrupt(rng, "".join(_balanced(rng, 5000, 0.6)), 20)],
            ["()" * 100000],
            ["(" * 100000 + ")" * 100000],
            ["".join(_balanced(rng, 200000, 0.5))],
            [_corrupt(rng, _balanced(rng, 200000, 0.55), 30)],
            ["".join(rng.choice("()[]{}") for _ in range(200000))],
        ],
        time_limit_ms=3000,
        reference='''
class Solution:
    def countBalancedSlices(self, s: str) -> int:
        match = {")": "(", "]": "[", "}": "{"}
        n = len(s)
        ways = [0] * (n + 1)  # ways[i + 1] = balanced slices ending at i
        stack = []
        total = 0
        for i, c in enumerate(s):
            if c in "([{":
                stack.append(i)
            else:
                if stack and s[stack[-1]] == match[c]:
                    j = stack.pop()
                    w = ways[j] + 1
                    ways[i + 1] = w
                    total += w
                else:
                    stack.clear()
        return total
''',
    ),
]
