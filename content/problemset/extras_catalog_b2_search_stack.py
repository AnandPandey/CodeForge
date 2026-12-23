"""
Judged versions of catalog problems (binary search, sliding window, stack,
greedy, heap) written for CodeForge: original statements, LeetCode-compatible
signatures.
"""
from cf import problem, fn, ints, distinct, word


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def _insert_cases(rng):
    cases = [[[4], 4], [[4], 1], [[4], 9], [[-5, 0, 8], -5], [[-5, 0, 8], 3], [[-5, 0, 8], 8]]
    for n in [10, 1000, 100000]:
        nums = sorted(distinct(rng, n, -50000, 50000))
        cases.append([nums, rng.choice(nums)])
        cases.append([nums, nums[0] - 1])
        cases.append([nums, nums[-1] + 1])
        cases.append([nums, nums[n // 2] + 0 if n < 2 else nums[n // 2] - 1])
    return cases


def _pairs_cases(rng):
    cases = [[[1], [1], 1], [[5], [1, 2, 3], 100], [[3, 1, 2], [8, 5, 8], 16], [[10**5] * 4, [10**5] * 4, 10**10],
             [[7, 7, 7], [1, 1, 1], 7]]
    for n, m, hi in [(10, 12, 20), (1000, 1000, 10**5), (60000, 60000, 10**5), (60000, 60000, 10**5)]:
        sp = ints(rng, n, 1, hi)
        po = ints(rng, m, 1, hi)
        cases.append([sp, po, rng.randint(1, hi * hi // 2 + 1)])
    return cases


def _ship_cases(rng):
    cases = [[[7], 1], [[1, 1, 1, 1], 4], [[1, 1, 1, 1], 1], [[500] * 6, 3], [[3, 2, 2, 4, 1, 4], 3]]
    for n in [12, 1000, 50000]:
        w = ints(rng, n, 1, 500)
        cases.append([w, rng.randint(1, n)])
        cases.append([w, rng.randint(1, max(1, n // 50))])
    cases.append([ints(rng, 50000, 1, 500), 50000])
    return cases


def _split_cases(rng):
    cases = [[[5], 1], [[0, 0, 0], 3], [[1, 2, 3, 4, 5], 5], [[1, 2, 3, 4, 5], 1], [[10, 5, 13, 4, 8, 4, 5, 11, 14, 9, 16, 10, 20, 8], 8]]
    for n, k in [(10, 3), (500, 7), (1000, 50), (1000, 2), (1000, 1000 // 25)]:
        cases.append([ints(rng, n, 0, 10**6), k])
    cases.append([[10**6] * 1000, 50])
    return cases


def _minsub_cases(rng):
    cases = [[1, [1]], [5, [1, 1]], [7, [2, 3, 1, 2, 4, 3]], [4, [1, 4, 4]], [11, [1, 1, 1, 1, 1, 1, 1, 1]]]
    for n in [10, 1000, 100000]:
        a = ints(rng, n, 1, 10**4)
        s = sum(a)
        cases.append([rng.randint(1, s), a])
        cases.append([s, a])
        cases.append([s + 1, a])
        cases.append([max(1, s // 3), a])
    cases.append([10**9, [10**4] * 100000])
    return cases


def _fruit_cases(rng):
    cases = [[[0]], [[0, 1]], [[1, 2, 3, 2, 2]], [[0, 0, 0, 0]], [[0, 1, 2, 3, 4]]]
    for n, t in [(15, 3), (1000, 3), (100000, 2), (100000, 3), (100000, 50), (100000, 100000)]:
        cases.append([ints(rng, n, 0, t - 1)])
    runs = []
    while len(runs) < 99000:
        runs += [rng.randint(0, 5)] * rng.randint(1, 3000)
    cases.append([runs[:100000]])
    return cases


def _freq_cases(rng):
    cases = [[[5], 0], [[5], 100], [[1, 1, 1], 0], [[1, 4, 8, 13], 5], [[3, 9, 6], 2]]
    for n, hi, kmax in [(12, 20, 30), (1000, 1000, 5000), (100000, 100000, 100000), (100000, 100000, 10), (100000, 1000, 10**5)]:
        cases.append([ints(rng, n, 1, hi), rng.randint(0, kmax)])
    cases.append([[10**5] * 100000, 10**5])
    cases.append([list(range(1, 100001)), 10**5])
    return cases


def _decode_len(s):
    stack = [(1, [])]
    num = 0
    for ch in s:
        if ch.isdigit():
            num = num * 10 + int(ch)
        elif ch == "[":
            stack.append((num, []))
            num = 0
        elif ch == "]":
            k, parts = stack.pop()
            stack[-1][1].append(k * sum(parts))
        else:
            stack[-1][1].append(1)
    return sum(stack[0][1])


def _enc(rng, depth, budget):
    out = []
    while budget > 0 and rng.random() < 0.85:
        if depth > 0 and rng.random() < 0.5:
            inner = _enc(rng, depth - 1, budget // 2)
            if inner:
                piece = str(rng.randint(1, 9)) + "[" + inner + "]"
                if rng.random() < 0.1:
                    piece = str(rng.randint(10, 30)) + piece[1:]
            else:
                piece = word(rng, 2)
        else:
            piece = word(rng, rng.randint(1, 4))
        out.append(piece)
        budget -= len(piece)
    return "".join(out)


def _decode_case(rng, depth, budget):
    for _ in range(20):
        s = _enc(rng, depth, budget)
        if s and len(s) <= 1000 and _decode_len(s) <= 100000:
            return [s]
    return ["2[ab]c"]


def _ast_cases(rng):
    cases = [[[7]], [[-7]], [[3, 3, 3]], [[-2, -1, 1, 2]], [[5, 10, -5]], [[8, -8]], [[10, 2, -5]], [[1, -1, -1, -1]],
             [[4, 5, -6, 7, -8, 2, 3]]]
    for n, hi in [(10, 5), (1000, 20), (10000, 1000), (10000, 10), (10000, 1000)]:
        a = []
        for _ in range(n):
            v = rng.randint(1, hi)
            a.append(v if rng.random() < 0.5 else -v)
        cases.append([a])
    cases.append([[rng.randint(1, 1000) for _ in range(5000)] + [-rng.randint(1, 1000) for _ in range(5000)]])
    cases.append([[1000] * 5000 + [-1000] * 5000])
    return cases


def _digits(rng, n, zero_p):
    out = [str(rng.randint(1, 9))]
    for _ in range(n - 1):
        out.append("0" if rng.random() < zero_p else str(rng.randint(0, 9)))
    return "".join(out)


def _rmk_cases(rng):
    cases = [["10", 2], ["10", 1], ["9", 1], ["112", 1], ["10200", 1], ["1432219", 3], ["100", 1], ["12345", 2], ["54321", 2],
             ["1111", 2], ["10001", 4]]
    for n, k in [(30, 10), (1000, 300), (100000, 50000), (100000, 99999), (100000, 10), (100000, 100000)]:
        cases.append([_digits(rng, n, 0.1), k])
    cases.append(["9" * 99999 + "1", 50000])
    cases.append(["".join(str((i + 1) % 10) for i in range(100000)), 70000])
    cases.append([_digits(rng, 100000, 0.7), 40000])
    return cases


def _path(rng, n):
    toks = ["a", "b", "..", ".", "", "c", "...", "dir_1", "x.y", "..", "..", "z9"]
    s = "/"
    parts = []
    while sum(len(p) + 1 for p in parts) < n:
        parts.append(rng.choice(toks))
    s += "/".join(parts)
    if rng.random() < 0.5:
        s += "/"
    return s[:3000]


def _path_cases(rng):
    cases = [["/"], ["/.."], ["/a/./b/../../c/"], ["/home//foo/"], ["/..."], ["/a/.../b/.."], ["////"], ["/a/b/c"], ["/../../x"],
             ["/.hidden/..a/b.."]]
    for n in [20, 300, 3000]:
        cases.append([_path(rng, n)])
        cases.append([_path(rng, n)])
    cases.append(["/" + "a/" * 1499])
    cases.append(["/" + "a/" * 500 + "../" * 500])
    return cases


def _candy_cases(rng):
    cases = [[[0]], [[1, 1, 1]], [[1, 2, 3, 4]], [[4, 3, 2, 1]], [[1, 3, 2, 2, 1]], [[1, 0, 2]], [[2, 2, 1, 2, 2]]]
    for n, hi in [(10, 5), (1000, 20), (20000, 20000), (20000, 3), (20000, 20000)]:
        cases.append([ints(rng, n, 0, hi)])
    cases.append([list(range(20000))])
    cases.append([list(range(20000, 0, -1))])
    cases.append([list(range(10000)) + list(range(10000, 0, -1))])
    return cases


def _city_cases(rng):
    cases = [[[[5, 9], [9, 5]]], [[[1, 1], [1, 1]]], [[[10, 20], [30, 200], [400, 50], [30, 20]]], [[[1, 1000], [1000, 1]]]]
    for n, hi in [(6, 20), (20, 1000), (100, 1000), (100, 1000), (100, 3)]:
        cases.append([[[rng.randint(1, hi), rng.randint(1, hi)] for _ in range(n)]])
    cases.append([[[1000, 1] for _ in range(50)] + [[1, 1000] for _ in range(50)]])
    return cases


def _trips(rng, n, cap, span, maxp):
    trips = []
    for _ in range(n):
        a = rng.randint(0, span - 1)
        b = rng.randint(a + 1, min(span, a + rng.randint(1, span)))
        trips.append([rng.randint(1, maxp), a, b])
    return [trips, cap]


def _car_cases(rng):
    cases = [[[[2, 1, 5], [3, 3, 7]], 4], [[[2, 1, 5], [3, 3, 7]], 5], [[[1, 0, 1]], 1], [[[5, 0, 1000]], 4],
             [[[3, 2, 4], [3, 4, 6]], 3], [[[2, 1, 2], [2, 2, 3], [2, 3, 4]], 2]]
    cases.append(_trips(rng, 8, 10, 15, 5))
    cases.append(_trips(rng, 8, 40, 15, 5))
    cases.append(_trips(rng, 1000, 100000, 1000, 100))
    for cap in [2500, 7000, 20000]:
        cases.append(_trips(rng, 1000, cap, 1000, 100))
    cases.append([[[1, i, i + 1] for i in range(1000)], 1])
    return cases


PROBLEMS = [
    problem(
        slug="search-insert-position",
        title="Search Insert Position",
        difficulty="EASY",
        topics=["binary-search"],
        tags=["binary-search", "array"],
        statement="""
`nums` is sorted in strictly increasing order. Return the index where `target` sits. If `target` is not in the array, return the index at which it would have to be inserted to keep the array sorted.

Your solution must run in `O(log n)` time.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `-10^5 <= nums[i], target <= 10^5`\n- `nums` is strictly increasing",
        hints=["Look for the first position whose value is at least `target`.", "If every element is smaller, that position is `n`."],
        editorial="A lower-bound binary search: keep `lo = 0, hi = n` and shrink toward the first index with `nums[i] >= target`. O(log n).",
        signature=fn("searchInsert", [("nums", "int[]"), ("target", "int")], "int"),
        samples=[([[2, 4, 6, 8], 6], "6 is found at index 2."), ([[2, 4, 6, 8], 5], "5 belongs between 4 and 6, at index 2."),
                 ([[2, 4, 6, 8], 100], "Larger than everything, so it goes at the end (index 4).")],
        hidden=_insert_cases,
        reference='''
class Solution:
    def searchInsert(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo
''',
    ),
    problem(
        slug="sqrtx",
        title="Sqrt(x)",
        difficulty="EASY",
        topics=["binary-search"],
        tags=["binary-search", "math"],
        statement="Given a non-negative integer `x`, return the integer part of its square root, i.e. the largest integer `r` with `r * r <= x`. Do not use a built-in power or square-root function.",
        constraints="- `0 <= x <= 2^31 - 1`",
        hints=["The answer lies between 0 and x (or a much tighter bound).", "Binary search on r; compare r*r with x, being careful about overflow in fixed-width languages (compare r with x / r instead)."],
        editorial="Binary search for the largest `r` with `r <= x // r`. O(log x).",
        signature=fn("mySqrt", [("x", "int")], "int"),
        samples=[([16], "4 * 4 = 16."), ([20], "4 * 4 <= 20 < 5 * 5, so 4.")],
        hidden=lambda rng: [[0], [1], [2], [3], [4], [8], [99], [2147395600], [2147395599], [2147483647], [rng.randint(10**6, 10**9)], [rng.randint(10**9, 2147483647)], [46340 * 46340], [46341 * 46341 - 1 if 46341 * 46341 - 1 <= 2147483647 else 2147483647]],
        reference='''
class Solution:
    def mySqrt(self, x: int) -> int:
        lo, hi = 0, min(x, 46341)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if mid * mid <= x:
                lo = mid
            else:
                hi = mid - 1
        return lo
''',
    ),
    problem(
        slug="capacity-to-ship-packages-within-d-days",
        title="Capacity to Ship Packages Within D Days",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search", "answer-search"],
        statement="""
Packages with the given `weights` must be shipped in the listed order, one conveyor run per day. Each day you load consecutive packages onto a ship until adding the next would exceed the ship's capacity; the rest wait for the next day. Packages cannot be reordered or split.

Return the smallest ship capacity that lets every package leave within `days` days.
""",
        constraints="- `1 <= days <= weights.length <= 5 * 10^4`\n- `1 <= weights[i] <= 500`",
        hints=["Feasibility is monotone in the capacity.", "Capacity ranges from `max(weights)` to `sum(weights)`.", "For a candidate capacity, simulate greedily and count days."],
        editorial="Binary search the capacity in `[max, sum]`; check with a greedy pass. O(n log(sum)).",
        signature=fn("shipWithinDays", [("weights", "int[]"), ("days", "int")], "int"),
        samples=[([[4, 4, 4, 4], 2], "Two days of two packages each need capacity 8."), ([[1, 2, 3, 4, 5, 6], 6], "One package a day: the heaviest is 6.")],
        hidden=_ship_cases,
        reference='''
class Solution:
    def shipWithinDays(self, weights: List[int], days: int) -> int:
        lo, hi = max(weights), sum(weights)
        while lo < hi:
            cap = (lo + hi) // 2
            need, cur = 1, 0
            for w in weights:
                if cur + w > cap:
                    need += 1
                    cur = 0
                cur += w
            if need <= days:
                hi = cap
            else:
                lo = cap + 1
        return lo
''',
    ),
    problem(
        slug="successful-pairs-of-spells-and-potions",
        title="Successful Pairs of Spells and Potions",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search", "sorting"],
        statement="""
`spells[i]` is the strength of the i-th spell and `potions[j]` the strength of the j-th potion. A spell and a potion form a successful pair when `spells[i] * potions[j] >= success`.

Return an array `pairs` of the same length as `spells`, where `pairs[i]` is the number of potions that form a successful pair with spell `i`.
""",
        constraints="- `1 <= spells.length, potions.length <= 6 * 10^4`\n- `1 <= spells[i], potions[j] <= 10^5`\n- `1 <= success <= 10^10`",
        hints=["Sort the potions once.", "For one spell, potions need to be at least `ceil(success / spell)`; count them with a binary search."],
        editorial="Sort `potions`; for each spell compute the minimum potion strength `ceil(success/spell)` and use `bisect_left`. O((n+m) log m).",
        signature=fn("successfulPairs", [("spells", "int[]"), ("potions", "int[]"), ("success", "long")], "int[]"),
        samples=[([[2, 5], [1, 3, 4], 10], "Spell 2 needs potion >= 5 (none); spell 5 needs >= 2 (3 and 4)."), ([[1], [1, 1], 1], "Every product is 1.")],
        hidden=_pairs_cases,
        reference='''
class Solution:
    def successfulPairs(self, spells: List[int], potions: List[int], success: int) -> List[int]:
        potions = sorted(potions)
        m = len(potions)
        return [m - bisect_left(potions, -(-success // s)) for s in spells]
''',
    ),
    problem(
        slug="split-array-largest-sum",
        title="Split Array Largest Sum",
        difficulty="HARD",
        topics=["binary-search"],
        tags=["binary-search", "greedy", "dp"],
        statement="""
Cut `nums` into exactly `k` non-empty contiguous pieces. The cost of a split is the largest piece sum. Return the minimum possible cost over all ways to split.
""",
        constraints="- `1 <= nums.length <= 1000`\n- `0 <= nums[i] <= 10^6`\n- `1 <= k <= min(50, nums.length)`",
        hints=["Guess the maximum allowed piece sum S; greedily count pieces needed.", "Fewer pieces are needed as S grows, so binary search S.", "Having fewer than k pieces is fine since a piece can always be cut further."],
        editorial="Binary search S in `[max, sum]`; greedy cut when the running sum would exceed S; feasible if pieces <= k. O(n log sum).",
        signature=fn("splitArray", [("nums", "int[]"), ("k", "int")], "int"),
        samples=[([[1, 5, 2, 8], 2], "Pieces [1,5,2] and [8]: largest sum 8."), ([[3, 3, 3], 3], "Each element alone.")],
        hidden=_split_cases,
        reference='''
class Solution:
    def splitArray(self, nums: List[int], k: int) -> int:
        lo, hi = max(nums), sum(nums)
        while lo < hi:
            cap = (lo + hi) // 2
            pieces, cur = 1, 0
            for x in nums:
                if cur + x > cap:
                    pieces += 1
                    cur = 0
                cur += x
            if pieces <= k:
                hi = cap
            else:
                lo = cap + 1
        return lo
''',
    ),
    problem(
        slug="minimum-size-subarray-sum",
        title="Minimum Size Subarray Sum",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["sliding-window", "array"],
        statement="""
Given an array of positive integers `nums` and a positive integer `target`, return the length of the shortest contiguous subarray whose sum is at least `target`. If no subarray qualifies, return `0`.
""",
        constraints="- `1 <= target <= 10^9`\n- `1 <= nums.length <= 10^5`\n- `1 <= nums[i] <= 10^4`",
        hints=["All values are positive, so extending a window only increases the sum.", "Grow the right end; while the sum is enough, record the length and shrink the left end."],
        editorial="Two pointers over positive numbers: each element is added and removed at most once. O(n).",
        signature=fn("minSubArrayLen", [("target", "int"), ("nums", "int[]")], "int"),
        samples=[([8, [3, 1, 4, 1, 5]], "No pair reaches 8 (best is 1+5=6), but [3,1,4] sums to 8, so 3."), ([100, [1, 2, 3]], "Total is only 6, so 0.")],
        hidden=_minsub_cases,
        reference='''
class Solution:
    def minSubArrayLen(self, target: int, nums: List[int]) -> int:
        best = len(nums) + 1
        left = total = 0
        for right, x in enumerate(nums):
            total += x
            while total >= target:
                best = min(best, right - left + 1)
                total -= nums[left]
                left += 1
        return best if best <= len(nums) else 0
''',
    ),
    problem(
        slug="fruit-into-baskets",
        title="Fruit into Basket",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["sliding-window", "hash-map"],
        statement="""
Trees stand in a row; `fruits[i]` is the type of fruit on tree `i`. You carry two baskets, each holding a single type of fruit (unlimited amount). Choose a starting tree and walk right, picking exactly one fruit from every tree you pass; you must stop as soon as a tree's fruit would not fit in either basket.

Return the largest number of fruits you can collect.
""",
        constraints="- `1 <= fruits.length <= 10^5`\n- `0 <= fruits[i] <= 10^5`",
        hints=["This is the longest subarray with at most two distinct values.", "Keep counts in a map; shrink from the left when there are three types."],
        editorial="Sliding window with a frequency map of the types inside it. O(n).",
        signature=fn("totalFruit", [("fruits", "int[]")], "int"),
        samples=[([[1, 2, 1, 1, 3]], "Take trees 0..3 (types 1,2,1,1)."), ([[4, 4, 4]], "One type, take all three.")],
        hidden=_fruit_cases,
        reference='''
class Solution:
    def totalFruit(self, fruits: List[int]) -> int:
        cnt = {}
        left = best = 0
        for right, f in enumerate(fruits):
            cnt[f] = cnt.get(f, 0) + 1
            while len(cnt) > 2:
                g = fruits[left]
                cnt[g] -= 1
                if cnt[g] == 0:
                    del cnt[g]
                left += 1
            best = max(best, right - left + 1)
        return best
''',
    ),
    problem(
        slug="frequency-of-the-most-frequent-element",
        title="Frequency of the Most Frequent Element",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["sliding-window", "sorting"],
        statement="""
In one operation you may add 1 to any element of `nums`. You can perform at most `k` operations in total. Return the largest possible number of equal elements you can obtain.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `1 <= nums[i] <= 10^5`\n- `0 <= k <= 10^5`",
        hints=["Order does not matter; sort first.", "Raise a window of the sorted array up to its largest element; the cost is `max * size - sum`.", "Shrink from the left while the cost exceeds k."],
        editorial="Sort, then keep a window `[l, r]` with cost `nums[r]*(r-l+1) - sum <= k`. O(n log n).",
        signature=fn("maxFrequency", [("nums", "int[]"), ("k", "int")], "int"),
        samples=[([[1, 2, 4], 5], "Raise 1 to 4 (3 ops) and 2 to 4 (2 ops): three 4s."), ([[7, 7], 0], "Already equal.")],
        hidden=_freq_cases,
        reference='''
class Solution:
    def maxFrequency(self, nums: List[int], k: int) -> int:
        nums = sorted(nums)
        left = total = best = 0
        for right, x in enumerate(nums):
            total += x
            while x * (right - left + 1) - total > k:
                total -= nums[left]
                left += 1
            best = max(best, right - left + 1)
        return best
''',
    ),
    problem(
        slug="decode-string",
        title="Decode String",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["stack", "string", "recursion"],
        statement="""
An encoded string uses the rule `k[text]`, meaning `text` repeated `k` times. Rules can be nested. The input is always well formed: brackets match, `k` is a positive integer, and digits only appear as repeat counts (never as plain characters).

Return the decoded string.
""",
        constraints="- `1 <= s.length <= 1000`\n- `s` contains lowercase letters, digits and `[` `]`\n- `1 <= k <= 300`\n- The decoded length is at most `10^5`",
        hints=["When you see `[`, remember what you have built so far and the multiplier.", "A stack of (prefix, count) pairs does it in one pass."],
        editorial="On `[` push the current string and count; on `]` pop and set `current = prefix + current * count`. Multi-digit counts are accumulated digit by digit.",
        signature=fn("decodeString", [("s", "string")], "string"),
        samples=[(["2[ab]c"], "abab then c."), (["x2[y3[z]]"], "Inner gives zzz, so y zzz twice after x.")],
        hidden=lambda rng: [["a"], ["10[a]"], ["3[a]2[bc]"], ["2[2[2[x]]]"], ["12[ab]"], ["abc"], _decode_case(rng, 3, 150), _decode_case(rng, 3, 300), _decode_case(rng, 2, 600), _decode_case(rng, 3, 900), ["2[" * 8 + "a" + "]" * 8], ["100[" + "ab" * 10 + "]"]],
        reference='''
class Solution:
    def decodeString(self, s: str) -> str:
        stack = []
        cur = []
        num = 0
        for ch in s:
            if ch.isdigit():
                num = num * 10 + int(ch)
            elif ch == '[':
                stack.append((cur, num))
                cur, num = [], 0
            elif ch == ']':
                prev, k = stack.pop()
                prev.append(''.join(cur) * k)
                cur = prev
            else:
                cur.append(ch)
        return ''.join(cur)
''',
    ),
    problem(
        slug="asteroid-collision",
        title="Asteroid Collision",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["stack", "simulation"],
        statement="""
Asteroids sit on a line; `asteroids[i]` encodes one: its absolute value is the size and its sign is the direction (positive moves right, negative moves left). All move at the same speed.

When two asteroids meet, the smaller one explodes; if equal in size both explode. Asteroids moving the same direction never meet. Return the state of the asteroids after all collisions, in their original left to right order.
""",
        constraints="- `1 <= asteroids.length <= 10^4`\n- `-1000 <= asteroids[i] <= 1000`, `asteroids[i] != 0`",
        hints=["Only a right-mover followed by a left-mover collide.", "Keep survivors on a stack; the incoming left-mover fights the top while the top moves right."],
        editorial="For each asteroid, while it moves left and the stack top moves right, compare sizes and pop/destroy accordingly. O(n) amortized.",
        signature=fn("asteroidCollision", [("asteroids", "int[]")], "int[]"),
        samples=[([[4, -2, 3]], "-2 is destroyed by 4; 3 follows 4 on the same direction."), ([[2, -5, 6]], "-5 destroys 2; nothing meets 6.")],
        hidden=_ast_cases,
        reference='''
class Solution:
    def asteroidCollision(self, asteroids: List[int]) -> List[int]:
        st = []
        for a in asteroids:
            alive = True
            while alive and a < 0 and st and st[-1] > 0:
                if st[-1] < -a:
                    st.pop()
                elif st[-1] == -a:
                    st.pop()
                    alive = False
                else:
                    alive = False
            if alive:
                st.append(a)
        return st
''',
    ),
    problem(
        slug="remove-k-digits",
        title="Remove K Digits",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["stack", "greedy", "monotonic-stack"],
        statement="""
`num` is a non-negative integer written as a digit string. Delete exactly `k` digits so that the number that remains is as small as possible, and return it as a string with no leading zeros. If nothing remains (or only zeros), return `"0"`.
""",
        constraints="- `1 <= num.length <= 10^5`\n- `0 <= k <= num.length`\n- `num` has no leading zeros except for the number 0 itself",
        hints=["A digit larger than its right neighbour should go first.", "Keep a stack that is non-decreasing; pop while the new digit is smaller and removals remain.", "Leftover removals come off the end."],
        editorial="Monotonic stack, then trim `k` from the tail, strip leading zeros, default to `0`. O(n).",
        signature=fn("removeKdigits", [("num", "string"), ("k", "int")], "string"),
        samples=[(["4321", 2], "Drop 4 and 3 to leave 21."), (["1020", 1], "Dropping 1 gives 020 which is 20.")],
        hidden=_rmk_cases,
        reference='''
class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        st = []
        for ch in num:
            while k and st and st[-1] > ch:
                st.pop()
                k -= 1
            st.append(ch)
        if k:
            st = st[:-k]
        return ''.join(st).lstrip('0') or '0'
''',
    ),
    problem(
        slug="simplify-path",
        title="Simplify Path",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["stack", "string"],
        statement="""
Convert an absolute Unix-style path into its canonical form. A single `.` means the current directory, `..` means the parent directory (staying at the root if already there), and repeated slashes count as one. Any other run of characters, including ones such as `...`, is an ordinary name.

The canonical path starts with `/`, separates names by exactly one `/`, has no trailing `/` (except for the root itself), and contains no `.` or `..` segments.
""",
        constraints="- `1 <= path.length <= 3000`\n- `path` consists of letters, digits, `.`, `_` and `/`, and starts with `/`",
        hints=["Split on `/`.", "Skip empty and `.`; pop for `..`; push anything else."],
        editorial="Split by `/`, process tokens with a stack, join with `/` and prefix a slash. O(n).",
        signature=fn("simplifyPath", [("path", "string")], "string"),
        samples=[(["/x/./y//z/../"], "z is removed by .. leaving /x/y."), (["/../.."], "Cannot go above the root.")],
        hidden=_path_cases,
        reference='''
class Solution:
    def simplifyPath(self, path: str) -> str:
        st = []
        for tok in path.split('/'):
            if tok == '' or tok == '.':
                continue
            if tok == '..':
                if st:
                    st.pop()
            else:
                st.append(tok)
        return '/' + '/'.join(st)
''',
    ),
    problem(
        slug="candy",
        title="Candy",
        difficulty="HARD",
        topics=["greedy"],
        tags=["greedy", "array"],
        statement="""
Children stand in a line with the given `ratings`. Give each child at least one candy, and give any child with a strictly higher rating than an adjacent child more candy than that neighbour. Return the minimum total number of candies needed.
""",
        constraints="- `1 <= ratings.length <= 2 * 10^4`\n- `0 <= ratings[i] <= 2 * 10^4`",
        hints=["Handle the left-neighbour rule and the right-neighbour rule separately.", "Take the maximum of the two requirements for each child."],
        editorial="Left-to-right pass sets `L[i] = L[i-1]+1` when rating rises; right-to-left pass sets `R[i]`; answer is `sum(max(L,R))`. O(n).",
        signature=fn("candy", [("ratings", "int[]")], "int"),
        samples=[([[1, 4, 2]], "Candies 1, 2, 1 = 4."), ([[2, 2, 2]], "Equal ratings need only one each.")],
        hidden=_candy_cases,
        reference='''
class Solution:
    def candy(self, ratings: List[int]) -> int:
        n = len(ratings)
        c = [1] * n
        for i in range(1, n):
            if ratings[i] > ratings[i - 1]:
                c[i] = c[i - 1] + 1
        for i in range(n - 2, -1, -1):
            if ratings[i] > ratings[i + 1] and c[i] <= c[i + 1]:
                c[i] = c[i + 1] + 1
        return sum(c)
''',
    ),
    problem(
        slug="two-city-scheduling",
        title="Two City Scheduling",
        difficulty="MEDIUM",
        topics=["greedy"],
        tags=["greedy", "sorting"],
        statement="""
A company interviews `2n` people. `costs[i] = [a, b]` is the cost of flying person `i` to city A (`a`) or city B (`b`). Exactly `n` people must go to each city. Return the minimum total cost.
""",
        constraints="- `2 <= costs.length <= 100`, and `costs.length` is even\n- `1 <= a, b <= 1000`",
        hints=["Start by sending everyone to A, then pick n people to switch to B.", "Switching person i changes the cost by `b - a`; switch the n smallest changes."],
        editorial="Sort by `a - b` and send the first n to A and the rest to B. O(n log n).",
        signature=fn("twoCitySchedCost", [("costs", "int[][]")], "int"),
        samples=[([[[10, 30], [40, 20]]], "Person 0 to A (10), person 1 to B (20)."), ([[[5, 5], [5, 5]]], "Everything costs 5.")],
        hidden=_city_cases,
        reference='''
class Solution:
    def twoCitySchedCost(self, costs: List[List[int]]) -> int:
        costs = sorted(costs, key=lambda c: c[0] - c[1])
        n = len(costs) // 2
        return sum(c[0] for c in costs[:n]) + sum(c[1] for c in costs[n:])
''',
    ),
    problem(
        slug="car-pooling",
        title="Car Pooling",
        difficulty="MEDIUM",
        topics=["heap"],
        tags=["heap", "sweep-line", "prefix-sum"],
        statement="""
A car drives east along a road and has `capacity` empty seats; it never turns around. `trips[i] = [passengers, from, to]` describes a group that boards at kilometre `from` and leaves at kilometre `to`. A group leaving at a point frees its seats before another group boards at that same point.

Return `true` if every trip can be served without ever exceeding the capacity, otherwise `false`.
""",
        constraints="- `1 <= trips.length <= 1000`\n- `1 <= passengers <= 100`\n- `0 <= from < to <= 1000`\n- `1 <= capacity <= 10^5`",
        hints=["Only the load at boarding points matters.", "Process trips by start; a min-heap of end points tells you whom to drop off first."],
        editorial="Sort trips by `from`, keep a min-heap of `(to, passengers)`; before boarding, pop all trips with `to <= from`; check the load. A difference array also works. O(n log n).",
        signature=fn("carPooling", [("trips", "int[][]"), ("capacity", "int")], "boolean"),
        samples=[([[[3, 0, 4], [2, 2, 6]], 5], "Peak load is 5, exactly the capacity."), ([[[3, 0, 4], [2, 2, 6]], 4], "Between km 2 and 4 five people are aboard.")],
        hidden=_car_cases,
        reference='''
class Solution:
    def carPooling(self, trips: List[List[int]], capacity: int) -> bool:
        load = 0
        heap = []
        for p, a, b in sorted(trips, key=lambda t: t[1]):
            while heap and heap[0][0] <= a:
                load -= heapq.heappop(heap)[1]
            load += p
            if load > capacity:
                return False
            heapq.heappush(heap, (b, p))
        return True
''',
    ),
]
