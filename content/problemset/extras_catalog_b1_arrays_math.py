"""
Judged versions of catalog problems (arrays, two pointers, math), written for
CodeForge with original statements and LeetCode-compatible signatures.
"""
from cf import problem, fn

AH = ["arrays-hashing"]
TP = ["two-pointers"]
MG = ["math-geometry"]


def _majority(rng, n, span=10**9):
    maj = rng.randint(-span, span)
    k = n // 2 + 1
    arr = [maj] * k + [rng.randint(-span, span) for _ in range(n - k)]
    rng.shuffle(arr)
    return [arr]


def _pivot_arr(rng, n_side, lo=-1000, hi=1000):
    left = [rng.randint(lo, hi) for _ in range(n_side)]
    right = left[:]
    rng.shuffle(right)
    return [left + [rng.randint(lo, hi)] + right]


def _rand(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def _to_roman(n):
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
            (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = []
    for v, s in vals:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)


def _merge_case(rng, m, n, lo=-100, hi=100):
    a = sorted(_rand(rng, m, lo, hi))
    b = sorted(_rand(rng, n, lo, hi))
    return [a + [0] * n, m, b, n]


def _fsum(rng, n, lo, hi, target):
    return [_rand(rng, n, lo, hi), target]


def _boats(rng, n, limit, lo=1):
    return [_rand(rng, n, lo, limit), limit]


def _prices(rng, n, hi):
    return [_rand(rng, n, 0, hi)]


def _walk_prices(rng, n):
    p = 5000
    out = []
    for _ in range(n):
        p = min(10000, max(0, p + rng.randint(-300, 300)))
        out.append(p)
    return [out]


def _fmp(rng, n):
    arr = list(range(1, n + 1))
    rng.shuffle(arr)
    hole = rng.randint(0, n - 1)
    arr[hole] = rng.choice([-5, 0, n + 7, arr[(hole + 1) % n]])
    return [arr]


PROBLEMS = [
    problem(
        slug="majority-element", title="Majority Element", difficulty="EASY", topics=AH,
        tags=["array", "voting"],
        statement="""
You are given an integer array `nums`. One value in it occurs in strictly more than half of the positions. Find and return that value.

Such a value is guaranteed to exist for every input.
""",
        constraints="- `1 <= nums.length <= 50000`\n- `-10^9 <= nums[i] <= 10^9`\n- A value occupying more than `nums.length / 2` positions always exists.",
        hints=["Counting every value works, but can you avoid the extra memory?", "Pair off two different values and discard them: the majority value can never be fully cancelled."],
        editorial="Boyer-Moore voting: keep a candidate and a counter; matching values increment it, others decrement it, and at zero the next value becomes the candidate. Since the true majority outnumbers everything else combined, it survives. O(n) time, O(1) space. A hash-map count is also fine.",
        signature=fn("majorityElement", [("nums", "int[]")], "int"),
        samples=[([[4, 4, 1, 4, 2]], "Four appears three times out of five."), ([[9]], "A single element is its own majority.")],
        hidden=lambda rng: [[[7, 7]], [[-1, -1, 2]], [[3, 1, 3, 1, 3]], [[0, 0, 0, 0]], [[5, 6, 6, 5, 5, 6, 6]], _majority(rng, 101, 3), _majority(rng, 1000, 10**9), _majority(rng, 49999), _majority(rng, 50000, 5)],
        reference='''
class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        cand, cnt = 0, 0
        for x in nums:
            if cnt == 0:
                cand = x
            cnt += 1 if x == cand else -1
        return cand
''',
    ),
    problem(
        slug="find-pivot-index", title="Find Pivot Index", difficulty="EASY", topics=AH,
        tags=["array", "prefix-sum"],
        statement="""
A *pivot index* of an integer array is a position whose left-side sum equals its right-side sum, where neither side includes the element at the position itself. An empty side has sum `0`.

Return the leftmost pivot index of `nums`, or `-1` if there is none.
""",
        constraints="- `1 <= nums.length <= 100000`\n- `-1000 <= nums[i] <= 1000`",
        hints=["If you know the total and the running prefix, the right sum follows directly.", "right = total - prefix - nums[i]."],
        editorial="Compute the total once. Scan left to right keeping the sum of elements before `i`; `i` is a pivot when `prefix == total - prefix - nums[i]`. Return the first hit. O(n) time, O(1) space.",
        signature=fn("pivotIndex", [("nums", "int[]")], "int"),
        samples=[([[2, 1, 5, 1, 2]], "Left of index 2 sums to 3, right sums to 3."), ([[1, 2, 3]], "No position balances.")],
        hidden=lambda rng: [[[5]], [[0, 0, 0]], [[1, -1]], [[-1, -1, 0, 1, 1]], [[3, -3, 3]], [[1, 2, 3, 4]], _pivot_arr(rng, 50), _pivot_arr(rng, 49999), [_rand(rng, 100000, -1000, 1000)], [[1] * 100000]],
        reference='''
class Solution:
    def pivotIndex(self, nums: List[int]) -> int:
        total = sum(nums)
        pre = 0
        for i, x in enumerate(nums):
            if pre == total - pre - x:
                return i
            pre += x
        return -1
''',
    ),
    problem(
        slug="subarray-sum-equals-k", title="Subarray Sum Equals K", difficulty="MEDIUM", topics=AH,
        tags=["array", "hash-map", "prefix-sum"],
        statement="""
Given an integer array `nums` and an integer `k`, count the contiguous, non-empty subarrays whose elements add up to exactly `k`.

Elements may be negative or zero, so a sliding window is not enough.
""",
        constraints="- `1 <= nums.length <= 20000`\n- `-1000 <= nums[i] <= 1000`\n- `-10^7 <= k <= 10^7`",
        hints=["A subarray sum is a difference of two prefix sums.", "For each prefix, how many earlier prefixes equal `prefix - k`?"],
        editorial="Scan once, keeping a map from prefix-sum value to how many times it has occurred (seeded with `0 -> 1`). At each position add `count[prefix - k]` to the answer, then record the prefix. O(n) time and space; the O(n^2) double loop is too slow at the top size.",
        signature=fn("subarraySum", [("nums", "int[]"), ("k", "int")], "int"),
        samples=[([[2, -1, 3, 1], 3], "Subarrays [2,-1,3,-1?]: here [3] and [2,-1,... ] - see below: [3] and [2,-1,3,1] minus? Only [3] and [2,-1,... ]."), ([[1, 1, 1], 2], "Two overlapping windows of length two.")],
        hidden=lambda rng: [[[5], 5], [[5], 4], [[0, 0, 0], 0], [[1, -1, 1, -1], 0], [[-2, -2, -2], -4], [_rand(rng, 30, -5, 5), 3], [_rand(rng, 2000, -10, 10), 0], [[0] * 20000, 0], [[1] * 20000, 10000], [_rand(rng, 20000, -1000, 1000), 500], [_rand(rng, 20000, 0, 3), 7]],
        reference='''
class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        seen = {0: 1}
        pre = 0
        ans = 0
        for x in nums:
            pre += x
            ans += seen.get(pre - k, 0)
            seen[pre] = seen.get(pre, 0) + 1
        return ans
''',
    ),
    problem(
        slug="sort-colors", title="Sort Colors", difficulty="MEDIUM", topics=AH,
        tags=["array", "two-pointers", "sorting"],
        statement="""
`nums` contains only the values `0`, `1` and `2` (think of three paint colors). Rearrange it **in place** so that all `0`s come first, then all `1`s, then all `2`s.

Do not use a library sort. Nothing is returned; the array itself is checked.
""",
        constraints="- `1 <= nums.length <= 100000`\n- `nums[i]` is `0`, `1` or `2`",
        hints=["Counting each value and rewriting works in two passes.", "Can you do it in one pass with three regions: finished 0s, unknown, finished 2s?"],
        editorial="Dutch national flag: maintain `lo` (next slot for 0), `hi` (next slot for 2) and a scanner `i`. A 0 is swapped to `lo`, a 2 is swapped to `hi` (without advancing `i`), a 1 is skipped. One pass, O(1) extra space.",
        signature=fn("sortColors", [("nums", "int[]")], "void", output_param=0),
        samples=[([[2, 0, 1, 0]], "Zeros, then ones, then twos."), ([[1, 1]], "Already grouped.")],
        hidden=lambda rng: [[[0]], [[2, 1]], [[1, 0]], [[2, 2, 2]], [[0, 1, 2]], [[2, 1, 0]], [_rand(rng, 20, 0, 2)], [_rand(rng, 1000, 0, 2)], [[1] * 5000 + [0] * 5000 + [2] * 5000], [_rand(rng, 100000, 0, 2)]],
        reference='''
class Solution:
    def sortColors(self, nums: List[int]) -> None:
        lo, i, hi = 0, 0, len(nums) - 1
        while i <= hi:
            if nums[i] == 0:
                nums[lo], nums[i] = nums[i], nums[lo]
                lo += 1
                i += 1
            elif nums[i] == 2:
                nums[hi], nums[i] = nums[i], nums[hi]
                hi -= 1
            else:
                i += 1
''',
    ),
    problem(
        slug="largest-number", title="Largest Number", difficulty="MEDIUM", topics=AH,
        tags=["array", "string", "sorting", "greedy"],
        statement="""
Given non-negative integers `nums`, arrange them in some order and concatenate their decimal representations so that the resulting number is as large as possible. Return it as a string.

If the result would be all zeros, return exactly `"0"`.
""",
        constraints="- `1 <= nums.length <= 10000`\n- `0 <= nums[i] <= 10^9`",
        hints=["Sorting by numeric value fails: 9 should precede 81, but 30 should come after 3.", "Compare two numbers a and b by which of `a+b` and `b+a` (as strings) is larger."],
        editorial="Sort the decimal strings with the comparator `a` before `b` iff `a + b > b + a`; this ordering is a valid total preorder. Join the result; if the first piece is `0`, everything is zero, so return `0`. O(n log n * L).",
        signature=fn("largestNumber", [("nums", "int[]")], "string"),
        samples=[([[8, 89, 2]], "898 2 is larger than any other arrangement: 8982."), ([[0, 0]], "Only zeros collapse to a single 0.")],
        hidden=lambda rng: [[[0]], [[7]], [[10, 2]], [[3, 30, 34, 5, 9]], [[121, 12]], [[1, 1, 1]], [[0, 0, 0]], [[999999999, 99999999, 9999999]], [_rand(rng, 30, 0, 100)], [_rand(rng, 1000, 0, 10**9)], [_rand(rng, 10000, 0, 1000)], [[rng.choice([9, 91, 919, 9191, 1, 10]) for _ in range(10000)]]],
        reference='''
class Solution:
    def largestNumber(self, nums: List[int]) -> str:
        strs = sorted(map(str, nums), key=cmp_to_key(lambda a, b: -1 if a + b > b + a else (1 if a + b < b + a else 0)))
        res = "".join(strs)
        return "0" if res[0] == "0" else res
''',
    ),
    problem(
        slug="find-all-anagrams-in-a-string", title="Find All Anagrams in a String", difficulty="MEDIUM", topics=AH,
        tags=["string", "hash-map", "sliding-window"],
        statement="""
You get two lowercase strings `s` and `p`. A window of `s` is an *anagram start* if the substring of length `len(p)` beginning there is a rearrangement of `p`.

Return every such starting index in increasing order.
""",
        constraints="- `1 <= s.length, p.length <= 30000`\n- `s` and `p` contain only lowercase English letters",
        hints=["All windows have the same length, so slide one window.", "Keep letter counts for the window; when a letter enters or leaves, update only that count."],
        editorial="Maintain a 26-slot frequency difference between the current window and `p`, plus the number of non-zero slots. Slide the window one character at a time updating the two affected counts; the window matches when no slot differs. O(|s|) time.",
        signature=fn("findAnagrams", [("s", "string"), ("p", "string")], "list<int>"),
        samples=[(["abcab", "ab"], "Windows at 0 and 3 are both \"ab\"; the windows at 1 (bc) and 2 (ca) are not."), (["xyz", "q"], "No window matches.")],
        hidden=lambda rng: [["a", "a"], ["a", "b"], ["ab", "abc"], ["aaaa", "aa"], ["abab", "ab"], ["cbaebabacd", "abc"], ["baa", "aa"], ["".join(rng.choice("abc") for _ in range(60)), "abc"], ["".join(rng.choice("ab") for _ in range(30000)), "".join(rng.choice("ab") for _ in range(15000))], ["a" * 30000, "a" * 10000], ["".join(rng.choice("ab") for _ in range(30000)), "ab" * 3], ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(30000)), "abcdefghijklmnopqrstuvwxyz"[:12]]],
        reference='''
class Solution:
    def findAnagrams(self, s: str, p: str) -> List[int]:
        n, m = len(s), len(p)
        if m > n:
            return []
        diff = [0] * 26
        for c in p:
            diff[ord(c) - 97] -= 1
        bad = sum(1 for d in diff if d)
        res = []
        for i in range(n):
            for ch, delta in ((s[i], 1), (s[i - m] if i >= m else None, -1)):
                if ch is None:
                    continue
                j = ord(ch) - 97
                if diff[j] == 0:
                    bad += 1
                diff[j] += delta
                if diff[j] == 0:
                    bad -= 1
            if i >= m - 1 and bad == 0:
                res.append(i - m + 1)
        return res
''',
    ),
    problem(
        slug="best-time-to-buy-and-sell-stock-ii", title="Best Time to Buy and Sell Stock II", difficulty="MEDIUM", topics=AH,
        tags=["array", "greedy"],
        statement="""
`prices[i]` is the price of one share on day `i`. You may buy and sell as many times as you like, but you can hold at most one share at a time (sell before buying again; buying and selling on the same day is allowed).

Return the maximum total profit.
""",
        constraints="- `1 <= prices.length <= 30000`\n- `0 <= prices[i] <= 10000`",
        hints=["Any profitable stretch can be split into day-to-day gains.", "Is it ever worse to collect every positive day-over-day rise?"],
        editorial="A trade from day a to day b earns the sum of daily differences between them, so the total optimum is the sum of all positive consecutive differences. One pass, O(n) time, O(1) space.",
        signature=fn("maxProfit", [("prices", "int[]")], "int"),
        samples=[([[3, 2, 6, 5, 9]], "Buy at 2 sell at 6, buy at 5 sell at 9: 4 + 4 = 8."), ([[8, 6, 4]], "Prices only fall, so do nothing.")],
        hidden=lambda rng: [[[5]], [[1, 2]], [[2, 1]], [[4, 4, 4]], [[1, 2, 3, 4, 5]], [[5, 4, 3, 2, 1]], [[7, 1, 5, 3, 6, 4]], [[0, 10000, 0, 10000]], _prices(rng, 50, 20), _walk_prices(rng, 30000), _prices(rng, 30000, 10000), [[i % 2 * 10000 for i in range(30000)]]],
        reference='''
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        return sum(max(0, prices[i] - prices[i - 1]) for i in range(1, len(prices)))
''',
    ),
    problem(
        slug="first-missing-positive", title="First Missing Positive", difficulty="HARD", topics=AH,
        tags=["array", "hash-table", "in-place"],
        statement="""
Given an unsorted integer array `nums`, return the smallest positive integer (1, 2, 3, ...) that does not appear in it.

Aim for linear time using only constant extra space beyond the input array (you may rearrange the array).
""",
        constraints="- `1 <= nums.length <= 100000`\n- `-2^31 <= nums[i] <= 2^31 - 1`",
        hints=["For an array of length n, the answer is always between 1 and n+1.", "Try to put each value v in 1..n at index v-1, by swapping."],
        editorial="Only values in `[1, n]` matter. Walk the array and keep swapping `nums[i]` into slot `nums[i]-1` while it is in range and the target slot does not already hold it. Afterwards the first index `i` with `nums[i] != i+1` gives the answer `i+1`; if none, the answer is `n+1`. Each swap places one value permanently, so O(n).",
        signature=fn("firstMissingPositive", [("nums", "int[]")], "int"),
        samples=[([[3, -1, 1, 5]], "1 is present, 2 is not."), ([[1, 2, 3]], "Everything up to 3 is present, so 4.")],
        hidden=lambda rng: [[[1]], [[2]], [[-1]], [[0, 0]], [[2, 1]], [[7, 8, 9, 11, 12]], [[1, 1, 1, 1]], [[2147483647, -2147483648, 1]], [[4, 3, 2, 1, 6, 5]], _fmp(rng, 20), _fmp(rng, 100000), [list(range(1, 100001))], [_rand(rng, 100000, -2147483648, 2147483647)]],
        reference='''
class Solution:
    def firstMissingPositive(self, nums: List[int]) -> int:
        n = len(nums)
        for i in range(n):
            while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
                j = nums[i] - 1
                nums[i], nums[j] = nums[j], nums[i]
        for i in range(n):
            if nums[i] != i + 1:
                return i + 1
        return n + 1
''',
    ),
    problem(
        slug="move-zeroes", title="Move Zeroes", difficulty="EASY", topics=TP,
        tags=["array", "two-pointers", "in-place"],
        statement="""
Shift every `0` in `nums` to the end of the array **in place**, keeping the relative order of the non-zero values unchanged. Nothing is returned.
""",
        constraints="- `1 <= nums.length <= 100000`\n- `-2^31 <= nums[i] <= 2^31 - 1`",
        hints=["Keep a write pointer for the next non-zero slot.", "After copying all non-zero values forward, fill the rest with zeros (or swap as you go)."],
        editorial="Two pointers: `w` marks where the next non-zero belongs. Scan `r`; whenever `nums[r] != 0`, swap it with `nums[w]` and advance `w`. Order is preserved, one pass, O(1) extra space.",
        signature=fn("moveZeroes", [("nums", "int[]")], "void", output_param=0),
        samples=[([[0, 4, 0, 7]], "Non-zeros 4, 7 move forward, zeros trail."), ([[3, 1]], "Nothing to move.")],
        hidden=lambda rng: [[[0]], [[5]], [[0, 0, 0]], [[1, 2, 3]], [[0, 1]], [[1, 0]], [[-3, 0, 0, 2, 0, -1]], [[0, 0, 5, 0, 0]], [[0 if rng.random() < 0.5 else rng.randint(-100, 100) for _ in range(40)]], [[0 if rng.random() < 0.7 else rng.randint(-2147483648, 2147483647) for _ in range(100000)]], [[0] * 50000 + [1] * 50000]],
        reference='''
class Solution:
    def moveZeroes(self, nums: List[int]) -> None:
        w = 0
        for r in range(len(nums)):
            if nums[r] != 0:
                nums[w], nums[r] = nums[r], nums[w]
                w += 1
''',
    ),
    problem(
        slug="4sum", title="4Sum", difficulty="MEDIUM", topics=TP,
        tags=["array", "two-pointers", "sorting"],
        statement="""
Given an integer array `nums` and an integer `target`, list every **distinct** quadruplet of values `[a, b, c, d]` taken from four different positions of `nums` such that `a + b + c + d == target`.

Two quadruplets are the same if they hold the same multiset of values. The quadruplets may be returned in any order, and values inside a quadruplet may be in any order.
""",
        constraints="- `1 <= nums.length <= 200`\n- `-10^9 <= nums[i] <= 10^9`\n- `-10^9 <= target <= 10^9`",
        hints=["Sort first; duplicates then sit next to each other and are easy to skip.", "Fix two values with nested loops and finish with a two-pointer sweep."],
        editorial="Sort, loop over the first two indices (skipping repeated values), then run a left/right pointer sweep for the remaining pair, skipping duplicates after each hit. O(n^3). Use 64-bit arithmetic for sums in typed languages.",
        signature=fn("fourSum", [("nums", "int[]"), ("target", "int")], "list<list<int>>"),
        checker="ANY_ORDER_NESTED",
        samples=[([[1, 0, -1, 0, 2, -2], 0], "Three distinct quadruplets sum to zero."), ([[3, 3, 3, 3, 3], 12], "Only one distinct quadruplet despite many index choices.")],
        hidden=lambda rng: [[[1, 2, 3], 6], [[0, 0, 0, 0], 0], [[2, 2, 2, 2, 2], 8], [[-3, -1, 0, 2, 4, 5], 2], [[1000000000, 1000000000, 1000000000, 1000000000], -294967296], [[1000000000, 1000000000, 1000000000, 1000000000], 1000000000], _fsum(rng, 30, -10, 10, 0), _fsum(rng, 60, -3, 3, 1), _fsum(rng, 200, -100, 100, 0), [[0] * 200, 0], [[i - 100 for i in range(200)], 0], _fsum(rng, 200, -10**9, 10**9, 7)],
        reference='''
class Solution:
    def fourSum(self, nums: List[int], target: int) -> List[List[int]]:
        nums.sort()
        n = len(nums)
        res = []
        for i in range(n - 3):
            if i and nums[i] == nums[i - 1]:
                continue
            for j in range(i + 1, n - 2):
                if j > i + 1 and nums[j] == nums[j - 1]:
                    continue
                l, r = j + 1, n - 1
                need = target - nums[i] - nums[j]
                while l < r:
                    s = nums[l] + nums[r]
                    if s < need:
                        l += 1
                    elif s > need:
                        r -= 1
                    else:
                        res.append([nums[i], nums[j], nums[l], nums[r]])
                        l += 1
                        r -= 1
                        while l < r and nums[l] == nums[l - 1]:
                            l += 1
        return res
''',
    ),
    problem(
        slug="merge-sorted-array", title="Merge Sorted Array", difficulty="EASY", topics=TP,
        tags=["array", "two-pointers", "in-place"],
        statement="""
`nums1` has length `m + n`. Its first `m` entries are sorted ascending and its last `n` entries are placeholders (zeros) that give you room. `nums2` has `n` entries sorted ascending.

Merge `nums2` into `nums1` so that the whole of `nums1` is sorted ascending. Do it **in place**; nothing is returned.
""",
        constraints="- `0 <= m, n <= 2000`, `1 <= m + n`\n- `nums1.length == m + n`, `nums2.length == n`\n- `-10^9 <= nums1[i], nums2[j] <= 10^9`",
        hints=["Merging from the front would overwrite values you still need.", "Fill from the back: the largest remaining value goes to the last free slot."],
        editorial="Three pointers: `i = m-1`, `j = n-1`, `w = m+n-1`. Repeatedly place the larger of `nums1[i]` and `nums2[j]` at `w` and step back. When `nums2` is exhausted the rest of `nums1` is already in place. O(m + n), O(1) space.",
        signature=fn("merge", [("nums1", "int[]"), ("m", "int"), ("nums2", "int[]"), ("n", "int")], "void", output_param=0),
        samples=[([[2, 5, 0, 0], 2, [3, 4], 2], "Interleave into 2, 3, 4, 5."), ([[7], 1, [], 0], "Nothing to merge in.")],
        hidden=lambda rng: [[[1], 1, [], 0], [[0], 0, [6], 1], [[0, 0, 0], 0, [1, 2, 3], 3], [[4, 5, 6, 0, 0, 0], 3, [1, 2, 3], 3], [[1, 2, 3, 0, 0, 0], 3, [4, 5, 6], 3], [[2, 2, 0, 0], 2, [2, 2], 2], _merge_case(rng, 10, 7), _merge_case(rng, 1, 6), _merge_case(rng, 6, 1), _merge_case(rng, 2000, 2000, -10**9, 10**9), _merge_case(rng, 2000, 1, -5, 5), _merge_case(rng, 1, 2000, -5, 5)],
        reference='''
class Solution:
    def merge(self, nums1: List[int], m: int, nums2: List[int], n: int) -> None:
        i, j, w = m - 1, n - 1, m + n - 1
        while j >= 0:
            if i >= 0 and nums1[i] > nums2[j]:
                nums1[w] = nums1[i]
                i -= 1
            else:
                nums1[w] = nums2[j]
                j -= 1
            w -= 1
''',
    ),
    problem(
        slug="boats-to-save-people", title="Boats to Save People", difficulty="MEDIUM", topics=TP,
        tags=["array", "two-pointers", "greedy", "sorting"],
        statement="""
`people[i]` is the weight of person `i`. Each lifeboat carries at most two people at once and at most `limit` total weight. Every person's weight is at most `limit`.

Return the smallest number of boats needed to carry everyone.
""",
        constraints="- `1 <= people.length <= 50000`\n- `1 <= people[i] <= limit <= 30000`",
        hints=["Look at the heaviest remaining person: who is the best partner for them?", "If even the lightest person cannot share, nobody can."],
        editorial="Sort. Use two pointers at the lightest and heaviest. The heaviest always departs; the lightest rides along if their sum is within `limit`. Count boats until the pointers cross. O(n log n).",
        signature=fn("numRescueBoats", [("people", "int[]"), ("limit", "int")], "int"),
        samples=[([[2, 5, 3, 4], 6], "Pair (2,4) and send 5 and 3 separately: 3 boats."), ([[4, 4], 8], "Both fit together.")],
        hidden=lambda rng: [[[1], 1], [[3, 3, 3], 3], [[1, 1, 1, 1], 5], [[5, 1, 4, 2], 6], [[3, 5, 3, 4], 5], [[1, 2], 3], _boats(rng, 30, 20), _boats(rng, 1000, 100), _boats(rng, 50000, 30000), _boats(rng, 50000, 30000, 14000), [[30000] * 50000, 30000], [[1] * 50000, 30000]],
        reference='''
class Solution:
    def numRescueBoats(self, people: List[int], limit: int) -> int:
        people.sort()
        i, j, boats = 0, len(people) - 1, 0
        while i <= j:
            if people[i] + people[j] <= limit:
                i += 1
            j -= 1
            boats += 1
        return boats
''',
    ),
    problem(
        slug="roman-to-integer", title="Roman to Integer", difficulty="EASY", topics=MG,
        tags=["math", "string", "hash-map"],
        statement="""
Convert a Roman numeral to an integer. The symbols are `I=1, V=5, X=10, L=50, C=100, D=500, M=1000`. Symbols are normally written from largest to smallest and added; the exceptions are the six subtractive pairs `IV`, `IX`, `XL`, `XC`, `CD`, `CM`, where a smaller symbol directly before a larger one is subtracted.

The input is always a valid numeral for a value from 1 to 3999.
""",
        constraints="- `1 <= s.length <= 15`\n- `s` is a valid Roman numeral representing a value in `[1, 3999]`",
        hints=["Walk the string and look at the next symbol.", "If the current value is smaller than the next one, subtract it; otherwise add it."],
        editorial="Map each symbol to its value; scan left to right, subtracting a value when the following symbol is larger and adding it otherwise. O(n).",
        signature=fn("romanToInt", [("s", "string")], "int"),
        samples=[(["XIV"], "10 + (5 - 1) = 14."), (["MMXL"], "2000 + 40 = 2040.")],
        hidden=lambda rng: [["I"], ["IV"], ["IX"], ["XL"], ["XC"], ["CD"], ["CM"], ["MMMCMXCIX"], ["MCMXCIV"], ["LVIII"], ["MMMDCCCLXXXVIII"]] + [[_to_roman(rng.randint(1, 3999))] for _ in range(4)],
        reference='''
class Solution:
    def romanToInt(self, s: str) -> int:
        v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        total = 0
        for i, c in enumerate(s):
            if i + 1 < len(s) and v[c] < v[s[i + 1]]:
                total -= v[c]
            else:
                total += v[c]
        return total
''',
    ),
    problem(
        slug="integer-to-roman", title="Integer to Roman", difficulty="MEDIUM", topics=MG,
        tags=["math", "string", "greedy"],
        statement="""
Write the positive integer `num` as a Roman numeral using the standard rules: symbols `I=1, V=5, X=10, L=50, C=100, D=500, M=1000`, and the six subtractive forms `IV=4, IX=9, XL=40, XC=90, CD=400, CM=900`. Each decimal digit is written separately (thousands, hundreds, tens, ones), never repeating a symbol more than three times in a row.
""",
        constraints="- `1 <= num <= 3999`",
        hints=["Handle the value as a table of denominations including the subtractive ones.", "Take the largest denomination that fits, repeatedly."],
        editorial="Greedy over the 13 denominations `1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1` in descending order, appending the symbol while it fits. O(1).",
        signature=fn("intToRoman", [("num", "int")], "string"),
        samples=[([14], "10 + 4 -> XIV."), ([2040], "MM then XL.")],
        hidden=lambda rng: [[1], [3], [4], [9], [40], [49], [90], [400], [944], [1994], [2444], [3999]] + [[rng.choice([77, 168, 349, 628, 1066, 2719, 3550, 3724])] for _ in range(3)],
        reference='''
class Solution:
    def intToRoman(self, num: int) -> str:
        table = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
        out = []
        for v, sym in table:
            while num >= v:
                out.append(sym)
                num -= v
        return "".join(out)
''',
    ),
]
