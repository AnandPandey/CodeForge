"""
Builds content/problems.json: CodeForge's curated problem set.

Every statement here is original writing for CodeForge. Problems cover classic
algorithmic ideas (which are not copyrightable); external links point to
well-known practice problems on the same idea for further study.

Each problem has a Python reference `Solution`; this script runs it on every
test input (generated deterministically from a fixed seed) to produce the
expected outputs, formatting values exactly like the judge drivers do.

Run:  python content/build_problems.py
"""
import json
import random
import os
import heapq
from collections import Counter, deque

OUT = os.path.join(os.path.dirname(__file__), "problems.json")
rng = random.Random(20261210)


# ---------------------------------------------------------------------------
# Serialization (must match lib/judge/harness.ts)
# ---------------------------------------------------------------------------
def fmt(v, t):
    if t == "boolean":
        return "true" if v else "false"
    if t == "double":
        return "%.5f" % v
    if t in ("int", "long"):
        return str(int(v))
    if t == "string":
        return json.dumps(v, ensure_ascii=False)
    inner = t[:-2]
    return "[" + ",".join(fmt(x, inner) for x in v) + "]"


def arg_line(v, t):
    # Inputs use the same notation as outputs (JSON), one argument per line.
    if t == "double":
        return repr(float(v))
    return fmt(v, t)


PROBLEMS = []


def problem(**kw):
    PROBLEMS.append(kw)


def ints(n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


# ===========================================================================
# Arrays & Hashing
# ===========================================================================
REF_PAIR_SUM = '''class Solution:
    def pairSum(self, nums, target):
        seen = {}
        for i, x in enumerate(nums):
            if target - x in seen:
                return [seen[target - x], i]
            seen[x] = i
        return []
'''


def gen_pair_sum():
    # Values are multiples of 4 except the answer pair (residues 1 and 2 mod 4),
    # so the target (residue 3 mod 4) can only be formed by that pair: unique answer.
    cases = []
    for n in [2, 5, 10, 50, 1000, 20000, 20000]:
        nums = [4 * v for v in rng.sample(range(-220000, 220000), n)]
        i, j = sorted(rng.sample(range(n), 2))
        nums[i] = 4 * rng.randint(-220000, 220000) + 1
        nums[j] = 4 * rng.randint(-220000, 220000) + 2
        cases.append([nums, nums[i] + nums[j]])
    return cases


problem(
    slug="pair-sum-indices",
    title="Pair Sum Indices",
    difficulty="EASY",
    topics=["arrays-hashing"],
    tags=["hash-map", "array"],
    statement=(
        "You are given an array of integers `nums` and an integer `target`.\n\n"
        "Exactly one pair of **different** positions `i < j` satisfies `nums[i] + nums[j] == target`. "
        "Return that pair as `[i, j]` (0-indexed, smaller index first).\n\n"
        "A quadratic scan works for small inputs; aim for a single pass."
    ),
    constraints="- `2 <= nums.length <= 10^5`\n- `-10^9 <= nums[i], target <= 2*10^9`\n- Exactly one valid pair exists.",
    hints=["For each value x, which other value would complete the pair?", "A hash map from value to index answers that in O(1)."],
    editorial="Scan left to right keeping a map `value -> index`. For `x` at index `j`, if `target - x` is already in the map at index `i`, return `[i, j]`. O(n) time, O(n) space.",
    external=("https://leetcode.com/problems/two-sum/", "Similar idea: LeetCode 1 (Two Sum)"),
    spec={"name": "pairSum", "params": [{"name": "nums", "type": "int[]"}, {"name": "target", "type": "int"}], "returnType": "int[]"},
    samples=[([[3, 8, 11, 15], 19], "nums[1] + nums[2] = 8 + 11 = 19."), ([[4, 4], 8], "The two 4s are at different positions.")],
    hidden=gen_pair_sum,
    ref=REF_PAIR_SUM,
)

problem(
    slug="duplicate-detector",
    title="Duplicate Detector",
    difficulty="EASY",
    topics=["arrays-hashing"],
    tags=["hash-set", "array"],
    statement="Given an integer array `nums`, return `true` if any value occurs at least twice, and `false` if every value is distinct.",
    constraints="- `1 <= nums.length <= 10^5`\n- `-10^9 <= nums[i] <= 10^9`",
    hints=["Remember what you have already seen."],
    editorial="Insert values into a hash set; the first value already present proves a duplicate. O(n).",
    external=("https://leetcode.com/problems/contains-duplicate/", "Similar idea: LeetCode 217"),
    spec={"name": "hasDuplicate", "params": [{"name": "nums", "type": "int[]"}], "returnType": "boolean"},
    samples=[([[7, 1, 9, 1]], "1 appears twice."), ([[5, 6, 7]], "All values are distinct.")],
    hidden=lambda: [[[42]], [rng.sample(range(10**6), 1000)], [ints(1000, 1, 600)], [rng.sample(range(-10**9, 10**9), 30000)],
                    [rng.sample(range(10**5), 29999) + [5]], [[-3, -3]]],
    ref='''class Solution:
    def hasDuplicate(self, nums):
        return len(set(nums)) != len(nums)
''',
)

REF_TOPK = '''from collections import Counter
class Solution:
    def topKFrequent(self, nums, k):
        c = Counter(nums)
        return [v for v, _ in sorted(c.items(), key=lambda p: (-p[1], p[0]))[:k]]
'''
problem(
    slug="most-frequent-values",
    title="Most Frequent Values",
    difficulty="MEDIUM",
    topics=["arrays-hashing", "heap"],
    tags=["hash-map", "sorting", "bucket-sort"],
    statement=(
        "Return the `k` values that occur most often in `nums`.\n\n"
        "Order the answer by frequency (highest first). When two values occur equally often, the **smaller value comes first**. "
        "`k` never exceeds the number of distinct values."
    ),
    constraints="- `1 <= nums.length <= 10^5`\n- `-10^4 <= nums[i] <= 10^4`\n- `1 <= k <=` number of distinct values",
    hints=["Count first.", "Bucket the values by their count, or sort (count desc, value asc)."],
    editorial="Count with a hash map, then sort the distinct values by `(-count, value)` and take the first k. Bucket sort by count gives O(n).",
    external=("https://leetcode.com/problems/top-k-frequent-elements/", "Similar idea: LeetCode 347"),
    spec={"name": "topKFrequent", "params": [{"name": "nums", "type": "int[]"}, {"name": "k", "type": "int"}], "returnType": "int[]"},
    samples=[([[4, 4, 4, 2, 2, 9], 2], "4 occurs 3 times, 2 occurs twice."), ([[5, 3, 3, 5, 1], 2], "3 and 5 both occur twice; 3 is smaller so it comes first.")],
    hidden=lambda: [[[1], 1], [ints(100, 1, 10), 3], [ints(5000, -50, 50), 10], [ints(30000, -10000, 10000), 25], [[2, 2, 1, 1, 3, 3], 3]],
    ref=REF_TOPK,
)

def product_case(n, twos):
    nums = [rng.choice([1, -1]) for _ in range(n)]
    for i in rng.sample(range(n), twos):
        nums[i] = 2
    return nums


problem(
    slug="product-except-self",
    title="Product of Everything Else",
    difficulty="MEDIUM",
    topics=["arrays-hashing"],
    tags=["prefix-product", "array"],
    statement=(
        "For each index `i` of `nums`, compute the product of all elements **except** `nums[i]`. "
        "Return the products as an array.\n\nSolve it without division, in O(n) time."
    ),
    constraints="- `2 <= nums.length <= 10^5`\n- `-30 <= nums[i] <= 30`\n- Every answer fits in a 32-bit signed integer.",
    hints=["The answer for i is (product of everything left of i) × (product of everything right of i)."],
    editorial="Fill `ans[i]` with the prefix product, then sweep from the right multiplying by a running suffix product.",
    external=("https://leetcode.com/problems/product-of-array-except-self/", "Similar idea: LeetCode 238"),
    spec={"name": "productExceptSelf", "params": [{"name": "nums", "type": "int[]"}], "returnType": "int[]"},
    samples=[([[2, 3, 4]], "[3*4, 2*4, 2*3]"), ([[0, 5, -1, 2]], "Only index 0 avoids the zero.")],
    hidden=lambda: [[[1, 1]], [[0, 0, 3]], [[-1, 2, -3, 4, -5]], [product_case(30000, 20)],
                    [[rng.choice([1, -1, 1, 1]) for _ in range(20000)] + [0]], [ints(12, -4, 4)]],
    ref='''class Solution:
    def productExceptSelf(self, nums):
        n = len(nums)
        ans = [1] * n
        for i in range(1, n):
            ans[i] = ans[i - 1] * nums[i - 1]
        suf = 1
        for i in range(n - 1, -1, -1):
            ans[i] *= suf
            suf *= nums[i]
        return ans
''',
)

problem(
    slug="longest-consecutive-run",
    title="Longest Consecutive Run",
    difficulty="MEDIUM",
    topics=["arrays-hashing"],
    tags=["hash-set"],
    statement="Given an unsorted array `nums`, return the length of the longest run of consecutive integers (`x, x+1, x+2, ...`) whose values all appear in `nums`. Order in the array does not matter. Aim for O(n).",
    constraints="- `0 <= nums.length <= 10^5`\n- `-10^9 <= nums[i] <= 10^9`",
    hints=["Only start counting from values x where x-1 is absent."],
    editorial="Put everything in a set. For each x with x-1 not in the set, walk x+1, x+2, ... Each value is visited O(1) times overall.",
    external=("https://leetcode.com/problems/longest-consecutive-sequence/", "Similar idea: LeetCode 128"),
    spec={"name": "longestRun", "params": [{"name": "nums", "type": "int[]"}], "returnType": "int"},
    samples=[([[10, 4, 20, 1, 3, 2]], "1, 2, 3, 4 is the longest run."), ([[]], "An empty array has no run.")],
    hidden=lambda: [[[5]], [[1, 2, 2, 3]], [ints(1000, 0, 2000)], [rng.sample(range(-20000, 20000), 30000)], [list(range(30000, 0, -1))], [ints(30000, -10**9, 10**9)]],
    ref='''class Solution:
    def longestRun(self, nums):
        s = set(nums)
        best = 0
        for x in s:
            if x - 1 not in s:
                y = x
                while y + 1 in s:
                    y += 1
                best = max(best, y - x + 1)
        return best
''',
)

# ===========================================================================
# Two Pointers
# ===========================================================================
def rand_text(n):
    alphabet = "abcAB c,.!19 "
    return "".join(rng.choice(alphabet) for _ in range(n))


def pal_text(n):
    half = "".join(rng.choice("abcxyz09") for _ in range(n))
    s = half + half[::-1]
    out = []
    for ch in s:
        out.append(ch.upper() if rng.random() < 0.3 else ch)
        if rng.random() < 0.2:
            out.append(rng.choice(" ,.:!-"))
    return "".join(out)


problem(
    slug="alphanumeric-palindrome",
    title="Alphanumeric Palindrome",
    difficulty="EASY",
    topics=["two-pointers"],
    tags=["string", "two-pointers"],
    statement="A string counts as a palindrome here if, after removing every character that is not a letter or digit and lower-casing the letters, it reads the same forwards and backwards. Return whether `s` is such a palindrome. An empty cleaned string is a palindrome.",
    constraints="- `1 <= s.length <= 2*10^5`\n- `s` consists of printable ASCII characters.",
    hints=["Walk one pointer from each end, skipping characters that do not count."],
    editorial="Two pointers converge from both ends, skipping non-alphanumerics and comparing lower-cased characters. O(n) time, O(1) space.",
    external=("https://leetcode.com/problems/valid-palindrome/", "Similar idea: LeetCode 125"),
    spec={"name": "isPalindrome", "params": [{"name": "s", "type": "string"}], "returnType": "boolean"},
    samples=[(["Step on no pets!"], "Cleaned: \"steponnopets\"."), (["Top 10, 01 pot"], "Cleaned: \"top1001pot\"."), (["race a car"], "\"raceacar\" is not a palindrome.")],
    hidden=lambda: [[" "], ["a."], ["0P"], [pal_text(10)], [pal_text(20000)], [rand_text(1000)], [pal_text(1000) + "q"]],
    ref='''class Solution:
    def isPalindrome(self, s):
        t = [c.lower() for c in s if c.isascii() and c.isalnum()]
        return t == t[::-1]
''',
)

problem(
    slug="widest-water-container",
    title="Widest Water Container",
    difficulty="MEDIUM",
    topics=["two-pointers"],
    tags=["greedy", "two-pointers"],
    statement="`heights[i]` is the height of a vertical wall at position `i`. Choosing two walls `i < j` forms a container holding `(j - i) * min(heights[i], heights[j])` units of water. Return the maximum amount any pair can hold.",
    constraints="- `2 <= heights.length <= 10^5`\n- `0 <= heights[i] <= 10^4`",
    hints=["Start with the widest pair.", "Moving the taller wall inward can never help."],
    editorial="Keep pointers at both ends; record the area and move the shorter wall inward. O(n).",
    external=("https://leetcode.com/problems/container-with-most-water/", "Similar idea: LeetCode 11"),
    spec={"name": "maxArea", "params": [{"name": "heights", "type": "int[]"}], "returnType": "int"},
    samples=[([[1, 8, 6, 2, 5, 4, 8, 3, 7]], "Walls at 1 and 8 (heights 8 and 7): 7 * 7 = 49."), ([[2, 2]], "1 * 2.")],
    hidden=lambda: [[[0, 0]], [[1, 2, 4, 3]], [ints(1000, 0, 10000)], [ints(30000, 0, 10000)], [list(range(1, 100001))], [[10000] + [1] * 29998 + [10000]]],
    ref='''class Solution:
    def maxArea(self, h):
        i, j, best = 0, len(h) - 1, 0
        while i < j:
            best = max(best, (j - i) * min(h[i], h[j]))
            if h[i] < h[j]:
                i += 1
            else:
                j -= 1
        return best
''',
)

problem(
    slug="zero-sum-triplets",
    title="Zero-Sum Triplets",
    difficulty="MEDIUM",
    topics=["two-pointers"],
    tags=["sorting", "two-pointers"],
    statement=(
        "Find every distinct triplet of values `[a, b, c]` taken from three different positions of `nums` with `a + b + c == 0`.\n\n"
        "Write each triplet in non-decreasing order, list the triplets in lexicographic order, and do not repeat a triplet."
    ),
    constraints="- `3 <= nums.length <= 2000`\n- `-10^5 <= nums[i] <= 10^5`",
    hints=["Sort first.", "Fix the first value, then use two pointers for the other two. Skip equal neighbours to avoid duplicates."],
    editorial="Sort; for each i (skipping repeats), run two pointers on the suffix looking for `-nums[i]`. O(n^2).",
    external=("https://leetcode.com/problems/3sum/", "Similar idea: LeetCode 15"),
    spec={"name": "threeSum", "params": [{"name": "nums", "type": "int[]"}], "returnType": "int[][]"},
    samples=[([[-1, 0, 1, 2, -1, -4]], "Two triplets sum to zero."), ([[1, 2, 3]], "No triplet works.")],
    hidden=lambda: [[[0, 0, 0, 0]], [ints(30, -10, 10)], [ints(300, -50, 50)], [ints(2000, -30000, 30000)], [ints(600, -2000, 2000)]],
    ref='''class Solution:
    def threeSum(self, nums):
        nums = sorted(nums)
        res = []
        n = len(nums)
        for i in range(n):
            if i and nums[i] == nums[i - 1]:
                continue
            lo, hi = i + 1, n - 1
            while lo < hi:
                s = nums[i] + nums[lo] + nums[hi]
                if s < 0:
                    lo += 1
                elif s > 0:
                    hi -= 1
                else:
                    res.append([nums[i], nums[lo], nums[hi]])
                    lo += 1
                    while lo < hi and nums[lo] == nums[lo - 1]:
                        lo += 1
                    hi -= 1
        return res
''',
)

# ===========================================================================
# Sliding Window
# ===========================================================================
problem(
    slug="single-trade-profit",
    title="Single Trade Profit",
    difficulty="EASY",
    topics=["sliding-window"],
    tags=["array", "greedy"],
    statement="`prices[d]` is an asset's price on day `d`. You may buy once and later sell once (selling strictly after buying). Return the maximum profit, or `0` if no trade makes money.",
    constraints="- `1 <= prices.length <= 10^5`\n- `0 <= prices[d] <= 10^4`",
    hints=["Track the cheapest price seen so far."],
    editorial="Sweep once, keeping the minimum price so far and the best `price - minSoFar`.",
    external=("https://leetcode.com/problems/best-time-to-buy-and-sell-stock/", "Similar idea: LeetCode 121"),
    spec={"name": "maxProfit", "params": [{"name": "prices", "type": "int[]"}], "returnType": "int"},
    samples=[([[9, 2, 6, 1, 7, 4]], "Buy at 1, sell at 7."), ([[8, 6, 3]], "Prices only fall.")],
    hidden=lambda: [[[5]], [[1, 2]], [ints(1000, 0, 10000)], [ints(30000, 0, 10000)], [list(range(30000, 0, -1))]],
    ref='''class Solution:
    def maxProfit(self, prices):
        lo, best = float("inf"), 0
        for p in prices:
            lo = min(lo, p)
            best = max(best, p - lo)
        return best
''',
)

problem(
    slug="longest-distinct-substring",
    title="Longest Distinct-Character Substring",
    difficulty="MEDIUM",
    topics=["sliding-window"],
    tags=["string", "hash-map", "sliding-window"],
    statement="Return the length of the longest contiguous substring of `s` in which no character repeats.",
    constraints="- `0 <= s.length <= 10^5`\n- `s` consists of lowercase English letters and digits.",
    hints=["Keep a window with no repeats; when a repeat enters, move the left edge past the previous occurrence."],
    editorial="Remember the last index of each character. The window's left edge jumps to `last[c] + 1` when needed. O(n).",
    external=("https://leetcode.com/problems/longest-substring-without-repeating-characters/", "Similar idea: LeetCode 3"),
    spec={"name": "longestDistinct", "params": [{"name": "s", "type": "string"}], "returnType": "int"},
    samples=[(["abcabcbb"], "\"abc\" has length 3."), (["pwwkew"], "\"wke\" has length 3."), ([""], "Empty string.")],
    hidden=lambda: [["a"], ["aaaa"], ["".join(rng.choice("abcdef") for _ in range(1000))], ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(30000))], ["abcdefghijklmnopqrstuvwxyz" * 100]],
    ref='''class Solution:
    def longestDistinct(self, s):
        last, left, best = {}, 0, 0
        for i, c in enumerate(s):
            if c in last and last[c] >= left:
                left = last[c] + 1
            last[c] = i
            best = max(best, i - left + 1)
        return best
''',
)


def window_case(n, m):
    s = "".join(rng.choice("ABCDEFabc") for _ in range(n))
    t = "".join(rng.choice("ABCabc") for _ in range(m))
    return [s, t]


problem(
    slug="smallest-covering-window",
    title="Smallest Covering Window",
    difficulty="HARD",
    topics=["sliding-window"],
    tags=["string", "hash-map", "sliding-window"],
    statement=(
        "Given strings `s` and `t`, return the shortest contiguous substring of `s` that contains every character of `t` "
        "**with multiplicity** (if `t` has two `a`s, the window needs at least two `a`s).\n\n"
        "If several shortest windows exist, return the one that starts earliest. If none exists, return the empty string `\"\"`."
    ),
    constraints="- `1 <= s.length, t.length <= 10^5`\n- Both strings consist of English letters (case-sensitive).",
    hints=["Expand the right edge until the window covers t, then shrink from the left while it still does."],
    editorial="Maintain counts of what is still missing. Expand right; whenever nothing is missing, shrink left as far as possible and record the window. O(|s| + |t|).",
    external=("https://leetcode.com/problems/minimum-window-substring/", "Similar idea: LeetCode 76"),
    spec={"name": "minWindow", "params": [{"name": "s", "type": "string"}, {"name": "t", "type": "string"}], "returnType": "string"},
    samples=[(["XADOBECODEBANC", "ABC"], "\"BANC\" is the shortest window containing A, B and C."), (["aa", "aaa"], "s has only two a's.")],
    hidden=lambda: [["a", "a"], ["ab", "b"], window_case(100, 3), window_case(5000, 20), window_case(30000, 50), ["abc" * 30000, "cba"], ["x" * 1000, "y"]],
    ref='''from collections import Counter
class Solution:
    def minWindow(self, s, t):
        need = Counter(t)
        missing = len(t)
        left = 0
        best = (float("inf"), 0)
        for right, c in enumerate(s):
            if need[c] > 0:
                missing -= 1
            need[c] -= 1
            if missing == 0:
                while need[s[left]] < 0:
                    need[s[left]] += 1
                    left += 1
                if right - left + 1 < best[0]:
                    best = (right - left + 1, left)
                need[s[left]] += 1
                missing += 1
                left += 1
        return "" if best[0] == float("inf") else s[best[1]:best[1] + best[0]]
''',
)

# ===========================================================================
# Stack
# ===========================================================================
def bracket_case(n, valid=True):
    pairs = {"(": ")", "[": "]", "{": "}"}
    if not valid:
        return "".join(rng.choice("()[]{}") for _ in range(n))
    stack, out = [], []
    while len(out) < n:
        if stack and (rng.random() < 0.5 or len(out) + len(stack) >= n):
            out.append(pairs[stack.pop()])
        else:
            o = rng.choice("([{")
            stack.append(o)
            out.append(o)
    while stack:
        out.append(pairs[stack.pop()])
    return "".join(out)


problem(
    slug="balanced-brackets",
    title="Balanced Brackets",
    difficulty="EASY",
    topics=["stack"],
    tags=["stack", "string"],
    statement="`s` contains only the characters `()[]{}`. Return `true` if every opening bracket is closed by the same type of bracket in the correct order, and every closing bracket matches an earlier opening one.",
    constraints="- `1 <= s.length <= 10^5`",
    hints=["The most recent unmatched opening bracket must be closed first."],
    editorial="Push opening brackets; on a closing bracket the top of the stack must be its partner. The stack must end empty.",
    external=("https://leetcode.com/problems/valid-parentheses/", "Similar idea: LeetCode 20"),
    spec={"name": "isBalanced", "params": [{"name": "s", "type": "string"}], "returnType": "boolean"},
    samples=[(["{[()]}()"], "Properly nested."), (["([)]"], "The ( is closed by ] — wrong type."), (["(("], "Unclosed brackets.")],
    hidden=lambda: [[")"], ["]["], [bracket_case(20)], [bracket_case(1000)], [bracket_case(30000)], [bracket_case(1000, False)], [bracket_case(29998) + "("]],
    ref='''class Solution:
    def isBalanced(self, s):
        pair = {")": "(", "]": "[", "}": "{"}
        st = []
        for c in s:
            if c in pair:
                if not st or st.pop() != pair[c]:
                    return False
            else:
                st.append(c)
        return not st
''',
)

problem(
    slug="days-until-warmer",
    title="Days Until Warmer",
    difficulty="MEDIUM",
    topics=["stack"],
    tags=["monotonic-stack"],
    statement="`temps[d]` is the temperature on day `d`. For each day, return how many days you must wait for a strictly warmer temperature, or `0` if no warmer day follows.",
    constraints="- `1 <= temps.length <= 10^5`\n- `-50 <= temps[d] <= 60`",
    hints=["Keep a stack of days still waiting for a warmer day, with decreasing temperatures."],
    editorial="Monotonic decreasing stack of indices. Each new day resolves every stacked day colder than it. O(n).",
    external=("https://leetcode.com/problems/daily-temperatures/", "Similar idea: LeetCode 739"),
    spec={"name": "daysUntilWarmer", "params": [{"name": "temps", "type": "int[]"}], "returnType": "int[]"},
    samples=[([[30, 28, 31, 25, 26, 35]], "Day 0 waits 2 days for 31; day 5 never sees a warmer day."), ([[10, 10, 10]], "Equal is not warmer.")],
    hidden=lambda: [[[0]], [list(range(60, -50, -1))], [ints(1000, -50, 60)], [ints(30000, -50, 60)], [list(range(-50, 60))]],
    ref='''class Solution:
    def daysUntilWarmer(self, t):
        ans = [0] * len(t)
        st = []
        for i, x in enumerate(t):
            while st and t[st[-1]] < x:
                j = st.pop()
                ans[j] = i - j
            st.append(i)
        return ans
''',
)


def rpn_case(n_ops):
    # Build a random expression tree and emit postfix; keep values small to avoid huge numbers.
    def build(depth):
        if depth == 0 or rng.random() < 0.25:
            return [str(rng.randint(-20, 20))]
        op = rng.choice(["+", "-", "*", "/"])
        left = build(depth - 1)
        right = build(depth - 1)
        if op == "/":
            right = [str(rng.choice([1, 2, 3, -2, 5, 7]))]
        if op == "*":
            right = [str(rng.randint(-3, 3))]
        return left + right + [op]
    return build(n_ops)


REF_RPN = '''class Solution:
    def evalPostfix(self, tokens):
        st = []
        for tok in tokens:
            if tok in ("+", "-", "*", "/"):
                b = st.pop()
                a = st.pop()
                if tok == "+":
                    st.append(a + b)
                elif tok == "-":
                    st.append(a - b)
                elif tok == "*":
                    st.append(a * b)
                else:
                    st.append(int(a / b))
            else:
                st.append(int(tok))
        return st[-1]
'''


def rpn_safe(depth):
    while True:
        toks = rpn_case(depth)
        ns = {}
        exec(REF_RPN, ns)
        try:
            v = ns["Solution"]().evalPostfix(toks)
        except ZeroDivisionError:
            continue
        # every intermediate value must fit in 32 bits; check loosely via result size
        if abs(v) < 2**31 - 1:
            return toks


problem(
    slug="postfix-evaluator",
    title="Postfix Evaluator",
    difficulty="MEDIUM",
    topics=["stack"],
    tags=["stack", "math"],
    statement=(
        "Evaluate an arithmetic expression written in postfix (reverse Polish) notation. `tokens` contains integers and the operators "
        "`+`, `-`, `*`, `/`. Division truncates toward zero. The expression is always valid, never divides by zero, and every intermediate "
        "value fits in a 32-bit signed integer."
    ),
    constraints="- `1 <= tokens.length <= 10^4`",
    hints=["Operands wait on a stack until their operator arrives."],
    editorial="Push numbers; for an operator pop b then a and push `a op b`. Be careful that division truncates toward zero in every language.",
    external=("https://leetcode.com/problems/evaluate-reverse-polish-notation/", "Similar idea: LeetCode 150"),
    spec={"name": "evalPostfix", "params": [{"name": "tokens", "type": "string[]"}], "returnType": "int"},
    samples=[([["4", "13", "5", "/", "+"]], "13 / 5 = 2, then 4 + 2 = 6."), ([["7", "-2", "/"]], "-3.5 truncates to -3.")],
    hidden=lambda: [[["42"]], [rpn_safe(3)], [rpn_safe(6)], [rpn_safe(9)], [rpn_safe(11)], [["-7", "2", "/"]]],
    ref=REF_RPN,
)

# ===========================================================================
# Binary Search
# ===========================================================================
def sorted_case(n):
    nums = sorted(rng.sample(range(-10**6, 10**6), n))
    target = rng.choice(nums) if rng.random() < 0.6 else rng.randint(-10**6, 10**6)
    return [nums, target]


problem(
    slug="sorted-array-search",
    title="Sorted Array Search",
    difficulty="EASY",
    topics=["binary-search"],
    tags=["binary-search"],
    statement="`nums` is sorted in strictly increasing order. Return the index of `target`, or `-1` if it is absent. Your solution should run in O(log n).",
    constraints="- `1 <= nums.length <= 10^5`\n- Values are distinct.",
    hints=["Compare with the middle element and discard half of the range."],
    editorial="Classic binary search on `[lo, hi]`.",
    external=("https://leetcode.com/problems/binary-search/", "Similar idea: LeetCode 704"),
    spec={"name": "search", "params": [{"name": "nums", "type": "int[]"}, {"name": "target", "type": "int"}], "returnType": "int"},
    samples=[([[-3, 0, 4, 9, 15], 9], "9 is at index 3."), ([[-3, 0, 4, 9, 15], 5], "5 is absent.")],
    hidden=lambda: [[[1], 1], [[1], 2], sorted_case(10), sorted_case(1000), sorted_case(30000), sorted_case(30000)],
    ref='''class Solution:
    def search(self, nums, target):
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
''',
)


def rotated_case(n):
    nums, target = sorted_case(n)
    k = rng.randint(0, n - 1)
    return [nums[k:] + nums[:k], target]


problem(
    slug="rotated-array-search",
    title="Search a Rotated Array",
    difficulty="MEDIUM",
    topics=["binary-search"],
    tags=["binary-search"],
    statement="A strictly increasing array was rotated at an unknown pivot (e.g. `[1,3,5,7,9]` may become `[7,9,1,3,5]`). Return the index of `target` in the rotated array `nums`, or `-1`. Aim for O(log n).",
    constraints="- `1 <= nums.length <= 10^5`\n- Values are distinct.",
    hints=["At least one half around the midpoint is sorted. Is the target inside it?"],
    editorial="At each step decide which half is sorted by comparing `nums[lo]` with `nums[mid]`, then check whether target lies within that half's range.",
    external=("https://leetcode.com/problems/search-in-rotated-sorted-array/", "Similar idea: LeetCode 33"),
    spec={"name": "searchRotated", "params": [{"name": "nums", "type": "int[]"}, {"name": "target", "type": "int"}], "returnType": "int"},
    samples=[([[7, 9, 1, 3, 5], 3], "3 is at index 3."), ([[7, 9, 1, 3, 5], 8], "Absent.")],
    hidden=lambda: [[[5], 5], [[3, 1], 1], rotated_case(10), rotated_case(1000), rotated_case(30000), rotated_case(30000)],
    ref='''class Solution:
    def searchRotated(self, nums, target):
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return -1
''',
)


def speed_case(n, maxp):
    piles = ints(n, 1, maxp)
    hours = rng.randint(n, n * 5)
    return [piles, hours]


problem(
    slug="minimum-reading-speed",
    title="Minimum Reading Speed",
    difficulty="MEDIUM",
    topics=["binary-search"],
    tags=["binary-search-on-answer"],
    statement=(
        "You have `books`, where `books[i]` is the number of pages in book `i`, and `hours` hours before an exam. "
        "Each hour you pick one book and read up to `k` pages of it (if fewer than `k` pages remain, you finish that book and rest for the rest of the hour). "
        "Return the minimum integer speed `k` that lets you finish every book within `hours` hours."
    ),
    constraints="- `1 <= books.length <= 10^4`\n- `books.length <= hours <= 10^9`\n- `1 <= books[i] <= 10^9`",
    hints=["If speed k works, every larger speed works too.", "Binary search on k; time needed is sum(ceil(b / k))."],
    editorial="Binary search k in `[1, max(books)]` using the monotone predicate `sum(ceil(b/k)) <= hours`. O(n log max).",
    external=("https://leetcode.com/problems/koko-eating-bananas/", "Similar idea: LeetCode 875"),
    spec={"name": "minSpeed", "params": [{"name": "books", "type": "int[]"}, {"name": "hours", "type": "int"}], "returnType": "int"},
    samples=[([[3, 6, 7, 11], 8], "Speed 4 takes 1+2+2+3 = 8 hours."), ([[30, 11, 23, 4, 20], 5], "One book per hour needs speed 30.")],
    hidden=lambda: [[[1], 1], [[300000000], 2], speed_case(100, 1000), speed_case(10000, 10**9), speed_case(10000, 10**6), [[10**9] * 10000, 10**9]],
    ref='''class Solution:
    def minSpeed(self, books, hours):
        lo, hi = 1, max(books)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum((b + mid - 1) // mid for b in books) <= hours:
                hi = mid
            else:
                lo = mid + 1
        return lo
''',
)

# ===========================================================================
# Linked List
# ===========================================================================
LL_NOTE = "\n\nThe list is given as an array of node values from head to tail, and you return the resulting list the same way. Treat it as a linked list: the intended solution only follows and rewires `next` pointers."
problem(
    slug="reverse-linked-list",
    title="Reverse a Linked List",
    difficulty="EASY",
    topics=["linked-list"],
    tags=["linked-list"],
    statement="Reverse a singly linked list." + LL_NOTE,
    constraints="- `0 <= length <= 10^5`\n- `-5000 <= value <= 5000`",
    hints=["Walk the list once, pointing each node back at the previous one."],
    editorial="Iterate with `prev`, `cur`, `next`; set `cur.next = prev` and advance. O(n) time, O(1) extra space.",
    external=("https://leetcode.com/problems/reverse-linked-list/", "Similar idea: LeetCode 206"),
    spec={"name": "reverseList", "params": [{"name": "values", "type": "int[]"}], "returnType": "int[]"},
    samples=[([[1, 2, 3, 4]], "4 -> 3 -> 2 -> 1"), ([[]], "An empty list stays empty.")],
    hidden=lambda: [[[7]], [ints(100, -5000, 5000)], [ints(30000, -5000, 5000)]],
    ref='''class Solution:
    def reverseList(self, values):
        return values[::-1]
''',
)

problem(
    slug="merge-sorted-lists",
    title="Merge Two Sorted Lists",
    difficulty="EASY",
    topics=["linked-list"],
    tags=["linked-list", "two-pointers"],
    statement="Two linked lists `a` and `b` are each sorted in non-decreasing order. Merge them into one sorted list by splicing their nodes together." + LL_NOTE,
    constraints="- `0 <= a.length, b.length <= 5*10^4`\n- `-10^5 <= value <= 10^5`",
    hints=["Use a dummy head and always take the smaller front node."],
    editorial="Dummy-head merge, O(n + m).",
    external=("https://leetcode.com/problems/merge-two-sorted-lists/", "Similar idea: LeetCode 21"),
    spec={"name": "mergeLists", "params": [{"name": "a", "type": "int[]"}, {"name": "b", "type": "int[]"}], "returnType": "int[]"},
    samples=[([[1, 4, 9], [2, 4, 5, 10]], "Interleave by value."), ([[], [0]], "One list is empty.")],
    hidden=lambda: [[[], []], [sorted(ints(10, -9, 9)), sorted(ints(3, -9, 9))], [sorted(ints(20000, -10**5, 10**5)), sorted(ints(20000, -10**5, 10**5))], [[1] * 1000, [1] * 1000]],
    ref='''class Solution:
    def mergeLists(self, a, b):
        return sorted(a + b)
''',
)

# ===========================================================================
# Trees
# ===========================================================================
def random_parent_tree(n, chain=False):
    parent = [-1] * n
    for i in range(1, n):
        parent[i] = i - 1 if chain else rng.randint(max(0, i - 50), i - 1)
    # shuffle labels
    perm = list(range(n))
    rng.shuffle(perm)
    out = [0] * n
    for i in range(n):
        out[perm[i]] = -1 if parent[i] == -1 else perm[parent[i]]
    return out


problem(
    slug="tree-height",
    title="Tree Height from Parent Array",
    difficulty="EASY",
    topics=["trees"],
    tags=["tree", "bfs", "dfs"],
    statement=(
        "A rooted tree has `n` nodes labelled `0..n-1`. `parent[i]` is the parent of node `i`, and exactly one node (the root) has `parent = -1`.\n\n"
        "Return the tree's height: the number of nodes on the longest path from the root down to a leaf."
    ),
    constraints="- `1 <= n <= 10^5`\n- The input describes a single valid tree.",
    hints=["Build child lists, then BFS level by level from the root.", "Recursion depth can reach n — prefer an iterative traversal."],
    editorial="Build children lists, BFS from the root counting levels. O(n). An iterative approach avoids stack overflow on path-shaped trees.",
    external=("https://leetcode.com/problems/maximum-depth-of-binary-tree/", "Related idea: LeetCode 104"),
    spec={"name": "treeHeight", "params": [{"name": "parent", "type": "int[]"}], "returnType": "int"},
    samples=[([[-1, 0, 0, 1, 3]], "Path 0 -> 1 -> 3 -> 4 has 4 nodes."), ([[-1]], "A single node.")],
    hidden=lambda: [[[1, -1]], [random_parent_tree(100)], [random_parent_tree(30000)], [random_parent_tree(30000, chain=True)]],
    ref='''from collections import deque
class Solution:
    def treeHeight(self, parent):
        n = len(parent)
        ch = [[] for _ in range(n)]
        root = 0
        for i, p in enumerate(parent):
            if p == -1:
                root = i
            else:
                ch[p].append(i)
        h = 0
        q = deque([root])
        while q:
            h += 1
            for _ in range(len(q)):
                u = q.popleft()
                q.extend(ch[u])
        return h
''',
)


def tree_edges(n):
    p = random_parent_tree(n)
    return [n, [[i, p[i]] for i in range(n) if p[i] != -1]]


problem(
    slug="tree-diameter",
    title="Tree Diameter",
    difficulty="MEDIUM",
    topics=["trees"],
    tags=["tree", "dfs", "bfs"],
    statement="An undirected tree has `n` nodes `0..n-1` and `n - 1` edges given as `[u, v]` pairs. Return the number of **edges** on the longest simple path between any two nodes.",
    constraints="- `1 <= n <= 10^5`",
    hints=["Run a BFS from any node to find the farthest node x.", "The farthest node from x gives the diameter."],
    editorial="Double BFS: farthest from an arbitrary node is one end of a diameter; the distance to the farthest node from it is the diameter. O(n).",
    external=("https://leetcode.com/problems/diameter-of-binary-tree/", "Related idea: LeetCode 543"),
    spec={"name": "diameter", "params": [{"name": "n", "type": "int"}, {"name": "edges", "type": "int[][]"}], "returnType": "int"},
    samples=[([5, [[0, 1], [1, 2], [1, 3], [3, 4]]], "Path 2-1-3-4 or 0-1-3-4 has 3 edges."), ([1, []], "One node, no edges.")],
    hidden=lambda: [[2, [[0, 1]]], tree_edges(50), tree_edges(5000), tree_edges(30000)],
    ref='''from collections import deque
class Solution:
    def diameter(self, n, edges):
        g = [[] for _ in range(n)]
        for u, v in edges:
            g[u].append(v)
            g[v].append(u)
        def bfs(s):
            d = [-1] * n
            d[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                for w in g[u]:
                    if d[w] < 0:
                        d[w] = d[u] + 1
                        q.append(w)
            far = max(range(n), key=lambda i: d[i])
            return far, d[far]
        x, _ = bfs(0)
        _, dist = bfs(x)
        return dist
''',
)

# ===========================================================================
# Tries
# ===========================================================================
def words_case(nw, nq, alpha="abc", maxlen=6):
    words = ["".join(rng.choice(alpha) for _ in range(rng.randint(1, maxlen))) for _ in range(nw)]
    queries = ["".join(rng.choice(alpha) for _ in range(rng.randint(1, maxlen))) for _ in range(nq)]
    return [words, queries]


problem(
    slug="prefix-counter",
    title="Prefix Counter",
    difficulty="MEDIUM",
    topics=["tries"],
    tags=["trie", "string"],
    statement="For each string in `queries`, count how many strings in `words` start with it (a word counts as starting with itself; duplicates in `words` count separately). Return the counts in query order.",
    constraints="- `1 <= words.length, queries.length <= 2*10^4`\n- Strings have length 1..20 and use lowercase letters.",
    hints=["Insert every word into a trie and store, at each node, how many words pass through it."],
    editorial="Trie with a pass-through counter per node. Each query walks its characters and reads the counter (0 if the path breaks).",
    external=("https://leetcode.com/problems/implement-trie-prefix-tree/", "Related idea: LeetCode 208"),
    spec={"name": "countPrefixes", "params": [{"name": "words", "type": "string[]"}, {"name": "queries", "type": "string[]"}], "returnType": "int[]"},
    samples=[([["apple", "app", "apply", "bat"], ["app", "ba", "c"]], "\"app\" prefixes three words."), ([["a", "a"], ["a"]], "Duplicates count twice.")],
    hidden=lambda: [words_case(5, 5), words_case(1000, 1000), words_case(20000, 20000, "abcdefghij", 20), words_case(20000, 20000, "ab", 12)],
    ref='''class Solution:
    def countPrefixes(self, words, queries):
        root = {}
        for w in words:
            node = root
            for c in w:
                node = node.setdefault(c, {})
                node["#"] = node.get("#", 0) + 1
        out = []
        for q in queries:
            node = root
            for c in q:
                if c not in node:
                    node = None
                    break
                node = node[c]
            out.append(0 if node is None else node.get("#", 0))
        return out
''',
)

# ===========================================================================
# Heap / Priority Queue
# ===========================================================================
problem(
    slug="kth-largest-value",
    title="K-th Largest Value",
    difficulty="MEDIUM",
    topics=["heap"],
    tags=["heap", "quickselect"],
    statement="Return the `k`-th largest value in `nums` (counting duplicates: in `[5,5,3]` the 2nd largest is 5).",
    constraints="- `1 <= k <= nums.length <= 10^5`\n- `-10^4 <= nums[i] <= 10^4`",
    hints=["A min-heap holding the k largest values seen so far has the answer on top."],
    editorial="Min-heap of size k: O(n log k). Quickselect averages O(n).",
    external=("https://leetcode.com/problems/kth-largest-element-in-an-array/", "Similar idea: LeetCode 215"),
    spec={"name": "kthLargest", "params": [{"name": "nums", "type": "int[]"}, {"name": "k", "type": "int"}], "returnType": "int"},
    samples=[([[3, 2, 1, 5, 6, 4], 2], "Sorted descending: 6, 5, ..."), ([[5, 5, 3], 2], "Duplicates count.")],
    hidden=lambda: [[[1], 1], [ints(1000, -10000, 10000), 500], [ints(30000, -10000, 10000), 1], [ints(30000, -10000, 10000), 30000], [ints(30000, -5, 5), 20000]],
    ref='''class Solution:
    def kthLargest(self, nums, k):
        return sorted(nums, reverse=True)[k - 1]
''',
)

problem(
    slug="merge-k-sorted",
    title="Merge K Sorted Arrays",
    difficulty="HARD",
    topics=["heap"],
    tags=["heap", "divide-and-conquer"],
    statement="`arrays` holds `k` arrays, each sorted in non-decreasing order. Return one sorted array containing all their elements. Aim for O(N log k) where N is the total number of elements.",
    constraints="- `0 <= k <= 10^4`\n- `0 <= N <= 10^5`\n- `-10^4 <= value <= 10^4`",
    hints=["Keep the current front of each array in a min-heap."],
    editorial="Push `(value, array, index)` for each non-empty array; repeatedly pop the minimum and push its successor. O(N log k).",
    external=("https://leetcode.com/problems/merge-k-sorted-lists/", "Similar idea: LeetCode 23"),
    spec={"name": "mergeK", "params": [{"name": "arrays", "type": "int[][]"}], "returnType": "int[]"},
    samples=[([[[1, 4, 5], [1, 3, 4], [2, 6]]], "All eight values in order."), ([[]], "No arrays.")],
    hidden=lambda: [[[[], [1]]], [[sorted(ints(rng.randint(0, 20), -100, 100)) for _ in range(30)]], [[sorted(ints(10, -10000, 10000)) for _ in range(10000)]], [[sorted(ints(20000, -10000, 10000)), sorted(ints(20000, -10000, 10000))]]],
    ref='''import heapq
class Solution:
    def mergeK(self, arrays):
        return list(heapq.merge(*arrays))
''',
)

# ===========================================================================
# Backtracking
# ===========================================================================
problem(
    slug="all-subsets",
    title="All Subsets",
    difficulty="MEDIUM",
    topics=["backtracking"],
    tags=["backtracking", "bit-manipulation"],
    statement="`nums` contains distinct integers. Return every subset (the power set). Write each subset in increasing order and list the subsets in lexicographic order, where a prefix comes before any longer list (so `[]` is first).",
    constraints="- `0 <= nums.length <= 12`\n- `-10 <= nums[i] <= 10`, all distinct",
    hints=["Sort nums; at each element decide include / exclude.", "Then sort the resulting lists."],
    editorial="Backtracking (or bitmasks) produces all 2^n subsets; sort each and then sort the list of subsets lexicographically.",
    external=("https://leetcode.com/problems/subsets/", "Similar idea: LeetCode 78"),
    spec={"name": "subsets", "params": [{"name": "nums", "type": "int[]"}], "returnType": "int[][]"},
    samples=[([[3, 1, 2]], "Eight subsets in lexicographic order."), ([[]], "Only the empty subset.")],
    hidden=lambda: [[[0]], [rng.sample(range(-10, 11), 5)], [rng.sample(range(-10, 11), 10)], [rng.sample(range(-10, 11), 12)]],
    ref='''class Solution:
    def subsets(self, nums):
        nums = sorted(nums)
        res = []
        for mask in range(1 << len(nums)):
            res.append([nums[i] for i in range(len(nums)) if mask >> i & 1])
        return sorted(res)
''',
)

problem(
    slug="peaceful-queens",
    title="Peaceful Queens",
    difficulty="HARD",
    topics=["backtracking"],
    tags=["backtracking", "bitmask"],
    statement="Count the ways to place `n` queens on an `n × n` chessboard so that no two queens share a row, column, or diagonal.",
    constraints="- `1 <= n <= 12`",
    hints=["Place one queen per row.", "Track used columns and both diagonal directions (bitmasks make this fast)."],
    editorial="Row-by-row backtracking with three bitmasks (columns, `r+c` diagonals, `r-c` diagonals).",
    external=("https://leetcode.com/problems/n-queens-ii/", "Similar idea: LeetCode 52"),
    spec={"name": "countQueens", "params": [{"name": "n", "type": "int"}], "returnType": "int"},
    samples=[([4], "Two arrangements exist on a 4×4 board."), ([1], "One queen, one way.")],
    hidden=lambda: [[2], [3], [6], [8], [10], [12]],
    ref='''class Solution:
    def countQueens(self, n):
        full = (1 << n) - 1
        def go(cols, d1, d2):
            if cols == full:
                return 1
            total = 0
            free = full & ~(cols | d1 | d2)
            while free:
                b = free & -free
                free ^= b
                total += go(cols | b, ((d1 | b) << 1) & full, (d2 | b) >> 1)
            return total
        return go(0, 0, 0)
''',
)

# ===========================================================================
# Graphs
# ===========================================================================
def grid_case(r, c, p=0.45):
    return ["".join("1" if rng.random() < p else "0" for _ in range(c)) for _ in range(r)]


problem(
    slug="island-count",
    title="Island Count",
    difficulty="MEDIUM",
    topics=["graphs"],
    tags=["bfs", "dfs", "union-find", "grid"],
    statement="`grid` is a map where each string is one row; `'1'` is land and `'0'` is water. An island is a group of land cells connected horizontally or vertically. Return the number of islands.",
    constraints="- `1 <= rows, cols <= 300`",
    hints=["Every unvisited land cell starts a new island; flood-fill it.", "Use an explicit stack/queue to avoid deep recursion."],
    editorial="Scan cells; on unvisited land increment the count and BFS/DFS to mark the whole island. O(rows × cols).",
    external=("https://leetcode.com/problems/number-of-islands/", "Similar idea: LeetCode 200"),
    spec={"name": "countIslands", "params": [{"name": "grid", "type": "string[]"}], "returnType": "int"},
    samples=[([["11000", "11000", "00100", "00011"]], "Three islands."), ([["0"]], "No land.")],
    hidden=lambda: [[["1"]], [grid_case(10, 10)], [grid_case(100, 100)], [grid_case(300, 300)], [grid_case(300, 300, 0.7)], [["1" * 300] * 300]],
    ref='''class Solution:
    def countIslands(self, grid):
        R, C = len(grid), len(grid[0])
        seen = [[False] * C for _ in range(R)]
        count = 0
        for r in range(R):
            for c in range(C):
                if grid[r][c] == "1" and not seen[r][c]:
                    count += 1
                    seen[r][c] = True
                    st = [(r, c)]
                    while st:
                        y, x = st.pop()
                        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                            if 0 <= ny < R and 0 <= nx < C and grid[ny][nx] == "1" and not seen[ny][nx]:
                                seen[ny][nx] = True
                                st.append((ny, nx))
        return count
''',
)


def prereq_case(n, m, acyclic=True):
    order = list(range(n))
    rng.shuffle(order)
    pos = {v: i for i, v in enumerate(order)}
    edges = set()
    while len(edges) < m:
        a, b = rng.sample(range(n), 2)
        if acyclic and pos[a] < pos[b]:
            a, b = b, a
        edges.add((a, b))
    return [n, [list(e) for e in edges]]


problem(
    slug="course-plan-feasible",
    title="Is the Course Plan Feasible?",
    difficulty="MEDIUM",
    topics=["graphs"],
    tags=["topological-sort", "graph"],
    statement="There are `n` courses `0..n-1`. Each pair `[a, b]` in `prereqs` means course `b` must be completed before course `a`. Return `true` if all courses can be completed in some order.",
    constraints="- `1 <= n <= 10^5`\n- `0 <= prereqs.length <= 2*10^5`\n- No pair repeats.",
    hints=["The plan is impossible exactly when the dependency graph has a cycle.", "Kahn's algorithm: repeatedly take courses with no remaining prerequisites."],
    editorial="Topological sort with in-degrees; feasible iff every course gets processed. O(n + m).",
    external=("https://leetcode.com/problems/course-schedule/", "Similar idea: LeetCode 207"),
    spec={"name": "canFinish", "params": [{"name": "n", "type": "int"}, {"name": "prereqs", "type": "int[][]"}], "returnType": "boolean"},
    samples=[([3, [[1, 0], [2, 1]]], "Take 0, then 1, then 2."), ([2, [[1, 0], [0, 1]]], "Each course requires the other.")],
    hidden=lambda: [[1, []], prereq_case(10, 15), prereq_case(10, 15, False), prereq_case(1000, 3000), prereq_case(30000, 60000), prereq_case(30000, 45000, False)],
    ref='''from collections import deque
class Solution:
    def canFinish(self, n, prereqs):
        g = [[] for _ in range(n)]
        indeg = [0] * n
        for a, b in prereqs:
            g[b].append(a)
            indeg[a] += 1
        q = deque(i for i in range(n) if indeg[i] == 0)
        done = 0
        while q:
            u = q.popleft()
            done += 1
            for v in g[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return done == n
''',
)

# ===========================================================================
# Advanced Graphs
# ===========================================================================
def delay_case(n, m):
    edges = set()
    while len(edges) < m:
        u, v = rng.sample(range(1, n + 1), 2)
        edges.add((u, v))
    return [n, [[u, v, rng.randint(0, 100)] for u, v in edges], rng.randint(1, n)]


problem(
    slug="signal-propagation-time",
    title="Signal Propagation Time",
    difficulty="MEDIUM",
    topics=["advanced-graphs"],
    tags=["dijkstra", "shortest-path"],
    statement="A network has nodes `1..n`. Each `[u, v, w]` in `links` is a one-way link from `u` to `v` taking `w` time units. A signal starts at node `k`. Return the time until **every** node has received it, or `-1` if some node never does.",
    constraints="- `1 <= n <= 10^4`\n- `0 <= links.length <= 5*10^4`\n- `0 <= w <= 100`",
    hints=["You need shortest-path distances from k to every node.", "All weights are non-negative: Dijkstra."],
    editorial="Dijkstra from k with a binary heap; the answer is the largest distance (or -1 if any node is unreachable). O(m log n).",
    external=("https://leetcode.com/problems/network-delay-time/", "Similar idea: LeetCode 743"),
    spec={"name": "propagationTime", "params": [{"name": "n", "type": "int"}, {"name": "links", "type": "int[][]"}, {"name": "k", "type": "int"}], "returnType": "int"},
    samples=[([4, [[2, 1, 1], [2, 3, 1], [3, 4, 1]], 2], "Node 4 is reached last, at time 2."), ([2, [[1, 2, 1]], 2], "Node 1 is never reached.")],
    hidden=lambda: [[1, [], 1], delay_case(10, 40), delay_case(1000, 10000), delay_case(10000, 20000), delay_case(10000, 9000)],
    ref='''import heapq
class Solution:
    def propagationTime(self, n, links, k):
        g = [[] for _ in range(n + 1)]
        for u, v, w in links:
            g[u].append((v, w))
        dist = [None] * (n + 1)
        pq = [(0, k)]
        while pq:
            d, u = heapq.heappop(pq)
            if dist[u] is not None:
                continue
            dist[u] = d
            for v, w in g[u]:
                if dist[v] is None:
                    heapq.heappush(pq, (d + w, v))
        if any(x is None for x in dist[1:]):
            return -1
        return max(dist[1:])
''',
)

problem(
    slug="cheapest-network",
    title="Cheapest Connecting Network",
    difficulty="HARD",
    topics=["advanced-graphs"],
    tags=["minimum-spanning-tree", "union-find"],
    statement="`n` offices `0..n-1` can be linked by cables. Each `[u, v, cost]` in `options` is a possible bidirectional cable. Return the minimum total cost to connect every office (directly or indirectly), or `-1` if impossible.",
    constraints="- `1 <= n <= 10^4`\n- `0 <= options.length <= 5*10^4`\n- `1 <= cost <= 10^4`",
    hints=["This is a minimum spanning tree.", "Kruskal: take cheapest cables first, skipping ones that would form a cycle (union-find)."],
    editorial="Kruskal with union-find; if fewer than n-1 edges are taken, the graph is disconnected. O(m log m).",
    external=("https://leetcode.com/problems/min-cost-to-connect-all-points/", "Related idea: LeetCode 1584"),
    spec={"name": "minCost", "params": [{"name": "n", "type": "int"}, {"name": "options", "type": "int[][]"}], "returnType": "int"},
    samples=[([4, [[0, 1, 3], [1, 2, 1], [0, 2, 2], [2, 3, 5]]], "Use 1-2 (1), 0-2 (2), 2-3 (5)."), ([3, [[0, 1, 4]]], "Office 2 cannot be reached.")],
    hidden=lambda: [[1, []], [n_ := 50, [[rng.randrange(n_), rng.randrange(n_), rng.randint(1, 10000)] for _ in range(200)]],
                    [n2 := 10000, [[i, rng.randrange(i), rng.randint(1, 10000)] for i in range(1, n2)] + [[rng.randrange(n2), rng.randrange(n2), rng.randint(1, 10000)] for _ in range(15000)]],
                    [1000, [[rng.randrange(1000), rng.randrange(1000), rng.randint(1, 10000)] for _ in range(1500)]]],
    ref='''class Solution:
    def minCost(self, n, options):
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        total, used = 0, 0
        for u, v, c in sorted(options, key=lambda e: e[2]):
            a, b = find(u), find(v)
            if a != b:
                parent[a] = b
                total += c
                used += 1
        return total if used == n - 1 else -1
''',
)

# ===========================================================================
# Greedy
# ===========================================================================
def jump_case(n, reachable=True):
    nums = [rng.randint(0, 3) for _ in range(n)]
    if reachable:
        i = 0
        while i < n - 1:
            nums[i] = max(nums[i], 1)
            i += 1
    return [nums]


problem(
    slug="reach-the-end",
    title="Reach the End",
    difficulty="MEDIUM",
    topics=["greedy"],
    tags=["greedy", "array"],
    statement="You start at index 0 of `nums`. From index `i` you may jump forward by any distance from `1` to `nums[i]`. Return `true` if you can reach the last index.",
    constraints="- `1 <= nums.length <= 10^5`\n- `0 <= nums[i] <= 10^5`",
    hints=["Track the farthest index reachable so far."],
    editorial="Sweep left to right maintaining `far = max(far, i + nums[i])`; fail if you reach an index beyond `far`. O(n).",
    external=("https://leetcode.com/problems/jump-game/", "Similar idea: LeetCode 55"),
    spec={"name": "canReachEnd", "params": [{"name": "nums", "type": "int[]"}], "returnType": "boolean"},
    samples=[([[2, 3, 1, 1, 4]], "0 -> 1 -> 4."), ([[3, 2, 1, 0, 4]], "Every path gets stuck at index 3.")],
    hidden=lambda: [[[0]], [[0, 1]], jump_case(100), jump_case(30000), jump_case(30000, False), [[30000] + [0] * 29999]],
    ref='''class Solution:
    def canReachEnd(self, nums):
        far = 0
        for i, x in enumerate(nums):
            if i > far:
                return False
            far = max(far, i + x)
        return True
''',
)

problem(
    slug="best-contiguous-sum",
    title="Best Contiguous Sum",
    difficulty="MEDIUM",
    topics=["greedy", "dynamic-programming"],
    tags=["kadane", "array"],
    statement="Return the largest sum of any non-empty contiguous subarray of `nums`.",
    constraints="- `1 <= nums.length <= 10^5`\n- `-10^4 <= nums[i] <= 10^4`",
    hints=["A running sum that drops below zero can only hurt what follows."],
    editorial="Kadane's algorithm: `cur = max(x, cur + x)`, `best = max(best, cur)`. O(n).",
    external=("https://leetcode.com/problems/maximum-subarray/", "Similar idea: LeetCode 53"),
    spec={"name": "maxSubarraySum", "params": [{"name": "nums", "type": "int[]"}], "returnType": "long"},
    samples=[([[-2, 1, -3, 4, -1, 2, 1, -5, 4]], "[4, -1, 2, 1] sums to 6."), ([[-4, -2, -7]], "The best single element is -2.")],
    hidden=lambda: [[[5]], [ints(1000, -10000, 10000)], [ints(30000, -10000, 10000)], [[10000] * 30000], [ints(30000, -10000, 100)]],
    ref='''class Solution:
    def maxSubarraySum(self, nums):
        best = cur = nums[0]
        for x in nums[1:]:
            cur = max(x, cur + x)
            best = max(best, cur)
        return best
''',
)

# ===========================================================================
# Intervals
# ===========================================================================
def interval_case(n, span):
    out = []
    for _ in range(n):
        a = rng.randint(0, span)
        out.append([a, a + rng.randint(0, span // 20 + 1)])
    return [out]


problem(
    slug="merge-overlapping-ranges",
    title="Merge Overlapping Ranges",
    difficulty="MEDIUM",
    topics=["intervals"],
    tags=["sorting", "intervals"],
    statement="Each `[start, end]` in `ranges` is a closed interval. Merge every group of overlapping intervals (intervals that touch, like `[1,3]` and `[3,5]`, also merge). Return the merged intervals sorted by start.",
    constraints="- `1 <= ranges.length <= 10^5`\n- `0 <= start <= end <= 10^9`",
    hints=["Sort by start; then each interval either extends the last merged one or starts a new one."],
    editorial="Sort by start; sweep, extending the current interval's end while the next start is <= current end. O(n log n).",
    external=("https://leetcode.com/problems/merge-intervals/", "Similar idea: LeetCode 56"),
    spec={"name": "mergeRanges", "params": [{"name": "ranges", "type": "int[][]"}], "returnType": "int[][]"},
    samples=[([[[8, 10], [1, 3], [2, 6], [15, 18]]], "[1,3] and [2,6] overlap."), ([[[1, 4], [4, 5]]], "Touching intervals merge.")],
    hidden=lambda: [[[[5, 5]]], interval_case(20, 100), interval_case(10000, 10**6), interval_case(30000, 10**9), [[[i, i + 1] for i in range(0, 60000, 2)]]],
    ref='''class Solution:
    def mergeRanges(self, ranges):
        out = []
        for s, e in sorted(ranges):
            if out and s <= out[-1][1]:
                out[-1][1] = max(out[-1][1], e)
            else:
                out.append([s, e])
        return out
''',
)

problem(
    slug="meeting-rooms-needed",
    title="Meeting Rooms Needed",
    difficulty="MEDIUM",
    topics=["intervals", "heap"],
    tags=["sweep-line", "heap", "intervals"],
    statement="Each `[start, end]` in `meetings` is a half-open time interval `[start, end)`: a meeting ending at time 10 frees its room for a meeting starting at 10. Return the minimum number of rooms needed to hold all meetings.",
    constraints="- `1 <= meetings.length <= 10^5`\n- `0 <= start < end <= 10^9`",
    hints=["Sort the start times and the end times separately and sweep."],
    editorial="Sweep events in time order (ends before starts at equal times) tracking the number of active meetings; or keep a min-heap of end times. O(n log n).",
    external=("https://leetcode.com/problems/meeting-rooms-ii/", "Similar idea: LeetCode 253"),
    spec={"name": "minRooms", "params": [{"name": "meetings", "type": "int[][]"}], "returnType": "int"},
    samples=[([[[0, 30], [5, 10], [15, 20]]], "[0,30) overlaps both others, which do not overlap each other."), ([[[1, 5], [5, 9]]], "Back-to-back meetings share a room.")],
    hidden=lambda: [[[[0, 1]]], [[[a, a + rng.randint(1, 50)] for a in ints(100, 0, 500)]], [[[a, a + rng.randint(1, 10**4)] for a in ints(30000, 0, 10**6)]], [[[0, 10**9]] * 1000]],
    ref='''class Solution:
    def minRooms(self, meetings):
        starts = sorted(s for s, _ in meetings)
        ends = sorted(e for _, e in meetings)
        rooms = best = 0
        j = 0
        for s in starts:
            while ends[j] <= s:
                j += 1
                rooms -= 1
            rooms += 1
            best = max(best, rooms)
        return best
''',
)

# ===========================================================================
# Dynamic Programming
# ===========================================================================
problem(
    slug="stair-climbing-ways",
    title="Stair Climbing Ways",
    difficulty="EASY",
    topics=["dynamic-programming"],
    tags=["dp", "fibonacci"],
    statement="A staircase has `n` steps. Each move climbs either 1 or 2 steps. Return the number of distinct move sequences that reach the top exactly.",
    constraints="- `1 <= n <= 70` (the answer fits in a signed 64-bit integer and is exactly representable as a double)",
    hints=["The last move was either 1 step or 2 steps."],
    editorial="`ways(n) = ways(n-1) + ways(n-2)` with `ways(1)=1, ways(2)=2`. O(n), O(1) space.",
    external=("https://leetcode.com/problems/climbing-stairs/", "Similar idea: LeetCode 70"),
    spec={"name": "climbWays", "params": [{"name": "n", "type": "int"}], "returnType": "long"},
    samples=[([3], "1+1+1, 1+2, 2+1."), ([1], "A single 1-step move.")],
    hidden=lambda: [[2], [10], [35], [50], [70]],
    ref='''class Solution:
    def climbWays(self, n):
        a, b = 1, 1
        for _ in range(n - 1):
            a, b = b, a + b
        return b
''',
)

problem(
    slug="fewest-coins",
    title="Fewest Coins",
    difficulty="MEDIUM",
    topics=["dynamic-programming"],
    tags=["dp", "unbounded-knapsack"],
    statement="`coins` lists coin denominations (unlimited supply of each). Return the fewest coins whose values sum to exactly `amount`, or `-1` if it cannot be done.",
    constraints="- `1 <= coins.length <= 12`\n- `1 <= coins[i] <= 10^4`\n- `0 <= amount <= 10^4`",
    hints=["Greedy (largest coin first) fails for coins like [1, 3, 4] and amount 6.", "best[x] = 1 + min(best[x - c])."],
    editorial="Bottom-up DP over amounts 0..amount. O(amount × coins).",
    external=("https://leetcode.com/problems/coin-change/", "Similar idea: LeetCode 322"),
    spec={"name": "fewestCoins", "params": [{"name": "coins", "type": "int[]"}, {"name": "amount", "type": "int"}], "returnType": "int"},
    samples=[([[1, 3, 4], 6], "3 + 3 uses two coins (greedy would use 4+1+1)."), ([[2], 3], "Odd amounts are impossible."), ([[7], 0], "Zero needs no coins.")],
    hidden=lambda: [[[1], 10000], [[5, 10, 25], 30], [rng.sample(range(1, 100), 6), 9999], [rng.sample(range(50, 10001), 12), 10000], [[3, 7, 405, 436], 8839]],
    ref='''class Solution:
    def fewestCoins(self, coins, amount):
        INF = float("inf")
        best = [0] + [INF] * amount
        for x in range(1, amount + 1):
            for c in coins:
                if c <= x and best[x - c] + 1 < best[x]:
                    best[x] = best[x - c] + 1
        return -1 if best[amount] == INF else best[amount]
''',
)

problem(
    slug="longest-rising-subsequence",
    title="Longest Rising Subsequence",
    difficulty="MEDIUM",
    topics=["dynamic-programming", "binary-search"],
    tags=["dp", "patience-sorting"],
    statement="Return the length of the longest strictly increasing subsequence of `nums` (elements keep their order but need not be adjacent).",
    constraints="- `1 <= nums.length <= 10^5`\n- `-10^9 <= nums[i] <= 10^9`",
    hints=["O(n^2) DP is too slow for the largest tests.", "Keep tails[k] = the smallest possible tail of a rising subsequence of length k+1."],
    editorial="Patience sorting: for each x, binary-search the first tail >= x and replace it (or append). The number of tails is the answer. O(n log n).",
    external=("https://leetcode.com/problems/longest-increasing-subsequence/", "Similar idea: LeetCode 300"),
    spec={"name": "lisLength", "params": [{"name": "nums", "type": "int[]"}], "returnType": "int"},
    samples=[([[10, 9, 2, 5, 3, 7, 101, 18]], "For example 2, 3, 7, 18."), ([[4, 4, 4]], "Strictly increasing: length 1.")],
    hidden=lambda: [[[1]], [ints(100, 0, 50)], [ints(30000, -10**9, 10**9)], [list(range(30000))], [list(range(30000, 0, -1))]],
    ref='''import bisect
class Solution:
    def lisLength(self, nums):
        tails = []
        for x in nums:
            i = bisect.bisect_left(tails, x)
            if i == len(tails):
                tails.append(x)
            else:
                tails[i] = x
        return len(tails)
''',
)

problem(
    slug="edit-distance",
    title="Edit Distance",
    difficulty="HARD",
    topics=["dynamic-programming"],
    tags=["dp", "string"],
    statement="Return the minimum number of single-character operations (insert, delete, or replace) needed to turn string `a` into string `b`.",
    constraints="- `0 <= a.length, b.length <= 2000`\n- Lowercase English letters.",
    hints=["dp[i][j] = distance between the first i chars of a and the first j chars of b."],
    editorial="Standard Levenshtein DP. O(|a|·|b|) time, O(min) space with a rolling row.",
    external=("https://leetcode.com/problems/edit-distance/", "Similar idea: LeetCode 72"),
    spec={"name": "editDistance", "params": [{"name": "a", "type": "string"}, {"name": "b", "type": "string"}], "returnType": "int"},
    samples=[(["kitten", "sitting"], "k→s, e→i, insert g."), (["", "abc"], "Three inserts.")],
    hidden=lambda: [["same", "same"], ["abc", ""], ["".join(rng.choice("ab") for _ in range(50)), "".join(rng.choice("ab") for _ in range(60))],
                    ["".join(rng.choice("abcd") for _ in range(1000)), "".join(rng.choice("abcd") for _ in range(1000))],
                    ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1500)), "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1500))]],
    ref='''class Solution:
    def editDistance(self, a, b):
        prev = list(range(len(b) + 1))
        for i in range(1, len(a) + 1):
            cur = [i] + [0] * len(b)
            ai = a[i - 1]
            for j in range(1, len(b) + 1):
                if ai == b[j - 1]:
                    cur[j] = prev[j - 1]
                else:
                    cur[j] = 1 + min(prev[j - 1], prev[j], cur[j - 1])
            prev = cur
        return prev[-1]
''',
)

problem(
    slug="grid-path-count",
    title="Grid Path Count",
    difficulty="MEDIUM",
    topics=["dynamic-programming"],
    tags=["dp", "grid"],
    statement="A robot starts at the top-left cell of `grid` (rows of `'.'` open cells and `'#'` walls) and may move only right or down. Return the number of distinct paths to the bottom-right cell, modulo `1000000007`. If the start or end is a wall the answer is 0.",
    constraints="- `1 <= rows, cols <= 500`",
    hints=["paths[r][c] = paths[r-1][c] + paths[r][c-1] for open cells."],
    editorial="2-D DP (or a single rolling row), taking the sum modulo 1e9+7. O(rows × cols).",
    external=("https://leetcode.com/problems/unique-paths-ii/", "Similar idea: LeetCode 63"),
    spec={"name": "countPaths", "params": [{"name": "grid", "type": "string[]"}], "returnType": "int"},
    samples=[([["...", ".#.", "..."]], "Go around the wall either way."), ([["#"]], "Start is a wall.")],
    hidden=lambda: [[["."]], [["." * 10] * 10], [["".join("#" if rng.random() < 0.1 else "." for _ in range(100)) for _ in range(100)]], [["." * 500] * 500], [["".join("#" if rng.random() < 0.05 else "." for _ in range(500)) for _ in range(500)]]],
    ref='''class Solution:
    def countPaths(self, grid):
        M = 10**9 + 7
        R, C = len(grid), len(grid[0])
        row = [0] * C
        for r in range(R):
            for c in range(C):
                if grid[r][c] == "#":
                    row[c] = 0
                elif r == 0 and c == 0:
                    row[c] = 1
                else:
                    row[c] = (row[c] + (row[c - 1] if c else 0)) % M
        return row[-1]
''',
)

# ===========================================================================
# Bit Manipulation
# ===========================================================================
def lonely_case(n):
    vals = rng.sample(range(-10**6, 10**6), n + 1)
    arr = vals[:n] * 2 + [vals[n]]
    rng.shuffle(arr)
    return [arr]


problem(
    slug="lonely-number",
    title="The Lonely Number",
    difficulty="EASY",
    topics=["bit-manipulation"],
    tags=["xor"],
    statement="Every value in `nums` appears exactly twice except for one value that appears once. Return that value using O(1) extra space.",
    constraints="- `1 <= nums.length <= 10^5` (odd)\n- `-10^6 <= nums[i] <= 10^6`",
    hints=["x XOR x = 0 and x XOR 0 = x."],
    editorial="XOR all values; pairs cancel out.",
    external=("https://leetcode.com/problems/single-number/", "Similar idea: LeetCode 136"),
    spec={"name": "lonelyNumber", "params": [{"name": "nums", "type": "int[]"}], "returnType": "int"},
    samples=[([[4, 1, 2, 1, 2]], "4 has no partner."), ([[-9]], "Only one value.")],
    hidden=lambda: [lonely_case(1), lonely_case(100), lonely_case(14999)],
    ref='''class Solution:
    def lonelyNumber(self, nums):
        r = 0
        for x in nums:
            r ^= x
        return r
''',
)

problem(
    slug="set-bit-table",
    title="Set Bit Table",
    difficulty="EASY",
    topics=["bit-manipulation", "dynamic-programming"],
    tags=["bit-counting", "dp"],
    statement="Return an array `ans` of length `n + 1` where `ans[i]` is the number of `1` bits in the binary representation of `i`.",
    constraints="- `0 <= n <= 10^5`",
    hints=["i has the same bits as i >> 1, plus its lowest bit."],
    editorial="`ans[i] = ans[i >> 1] + (i & 1)`. O(n).",
    external=("https://leetcode.com/problems/counting-bits/", "Similar idea: LeetCode 338"),
    spec={"name": "countBits", "params": [{"name": "n", "type": "int"}], "returnType": "int[]"},
    samples=[([5], "0, 1, 10, 11, 100, 101 in binary."), ([0], "Just 0.")],
    hidden=lambda: [[1], [64], [1000], [30000]],
    ref='''class Solution:
    def countBits(self, n):
        ans = [0] * (n + 1)
        for i in range(1, n + 1):
            ans[i] = ans[i >> 1] + (i & 1)
        return ans
''',
)

# ===========================================================================
# Math & Geometry
# ===========================================================================
problem(
    slug="rotate-square-grid",
    title="Rotate a Square Grid",
    difficulty="MEDIUM",
    topics=["math-geometry"],
    tags=["matrix"],
    statement="Rotate the `n × n` integer matrix `matrix` by 90 degrees clockwise and return it. (In languages with mutable arrays, try doing it in place: transpose, then reverse each row.)",
    constraints="- `1 <= n <= 500`\n- `-1000 <= matrix[i][j] <= 1000`",
    hints=["After a clockwise turn, row i becomes column n-1-i."],
    editorial="Transpose then reverse each row, or rotate four cells at a time layer by layer. O(n^2).",
    external=("https://leetcode.com/problems/rotate-image/", "Similar idea: LeetCode 48"),
    spec={"name": "rotate", "params": [{"name": "matrix", "type": "int[][]"}], "returnType": "int[][]"},
    samples=[([[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], "The first column (read bottom-up) becomes the first row."), ([[[5]]], "1×1 is unchanged.")],
    hidden=lambda: [[[[1, 2], [3, 4]]], [[ints(10, -1000, 1000) for _ in range(10)]], [[ints(300, -1000, 1000) for _ in range(300)]]],
    ref='''class Solution:
    def rotate(self, matrix):
        return [list(row) for row in zip(*matrix[::-1])]
''',
)

problem(
    slug="happy-number",
    title="Happy Number",
    difficulty="EASY",
    topics=["math-geometry", "arrays-hashing"],
    tags=["math", "cycle-detection"],
    statement="Start with a positive integer `n` and repeatedly replace it with the sum of the squares of its digits. `n` is *happy* if this process eventually reaches 1; otherwise it loops forever. Return whether `n` is happy.",
    constraints="- `1 <= n <= 2^31 - 1`",
    hints=["Detect the loop with a set of seen values, or with Floyd's tortoise and hare."],
    editorial="Iterate the digit-square map, stopping at 1 or at a repeated value. The values quickly fall below 243, so this is fast.",
    external=("https://leetcode.com/problems/happy-number/", "Similar idea: LeetCode 202"),
    spec={"name": "isHappy", "params": [{"name": "n", "type": "int"}], "returnType": "boolean"},
    samples=[([19], "1+81=82, 64+4=68, 36+64=100, 1+0+0=1."), ([2], "Enters a loop that never reaches 1.")],
    hidden=lambda: [[1], [7], [4], [2147483647], [1111111], [299999999]],
    ref='''class Solution:
    def isHappy(self, n):
        seen = set()
        while n != 1 and n not in seen:
            seen.add(n)
            n = sum(int(d) ** 2 for d in str(n))
        return n == 1
''',
)

problem(
    slug="points-on-a-line",
    title="Most Points on a Line",
    difficulty="HARD",
    topics=["math-geometry"],
    tags=["geometry", "hash-map", "gcd"],
    statement="`points` holds distinct integer points `[x, y]` in the plane. Return the largest number of them that lie on one straight line.",
    constraints="- `1 <= points.length <= 300`\n- `-10^4 <= x, y <= 10^4`\n- All points are distinct.",
    hints=["Fix one point and group the others by the direction to it.", "Represent a direction exactly as a reduced (dx, dy) pair using gcd — avoid floating point."],
    editorial="For each anchor, count normalized `(dx/g, dy/g)` directions (with a canonical sign). The best count + 1 over all anchors is the answer. O(n^2 log C).",
    external=("https://leetcode.com/problems/max-points-on-a-line/", "Similar idea: LeetCode 149"),
    spec={"name": "maxPointsOnLine", "params": [{"name": "points", "type": "int[][]"}], "returnType": "int"},
    samples=[([[[1, 1], [2, 2], [3, 3], [0, 4]]], "Three points lie on y = x."), ([[[0, 0]]], "A single point.")],
    hidden=lambda: [[[[0, 0], [1, 0]]], [[[x, 2 * x + 1] for x in range(-50, 50)] + [[3, 3], [4, 10], [100, -7]]],
                    [[list(p) for p in rng.sample([(x, y) for x in range(-20, 21) for y in range(-20, 21)], 300)]]],
    ref='''from math import gcd
from collections import Counter
class Solution:
    def maxPointsOnLine(self, points):
        n = len(points)
        if n <= 2:
            return n
        best = 1
        for i in range(n):
            c = Counter()
            for j in range(n):
                if i == j:
                    continue
                dx = points[j][0] - points[i][0]
                dy = points[j][1] - points[i][1]
                g = gcd(dx, dy)
                dx //= g
                dy //= g
                if dx < 0 or (dx == 0 and dy < 0):
                    dx, dy = -dx, -dy
                c[(dx, dy)] += 1
            best = max(best, max(c.values()) + 1)
        return best
''',
)


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
def build():
    out = []
    for p in PROBLEMS:
        spec = p["spec"]
        ns = {}
        exec(p["ref"], ns)
        sol = ns["Solution"]()
        method = getattr(sol, spec["name"])
        types = [x["type"] for x in spec["params"]]

        def make(args):
            import copy
            inp = "\n".join(arg_line(a, t) for a, t in zip(args, types)) + "\n"
            res = method(*copy.deepcopy(args))
            return inp, fmt(res, spec["returnType"]) + "\n"

        tests, examples = [], []
        for args, explanation in p["samples"]:
            inp, exp = make(args)
            tests.append({"input": inp, "expectedOutput": exp, "isSample": True})
            examples.append({"input": inp.strip(), "output": exp.strip(), "explanation": explanation})
        for args in p["hidden"]():
            inp, exp = make(args)
            tests.append({"input": inp, "expectedOutput": exp, "isSample": False})

        url, attribution = p["external"]
        out.append({
            "slug": p["slug"],
            "title": p["title"],
            "difficulty": p["difficulty"],
            "topics": p["topics"],
            "tags": p["tags"],
            "statement": p["statement"],
            "constraints": p["constraints"],
            "hints": p["hints"],
            "editorial": p["editorial"],
            "externalUrl": url,
            "attribution": attribution + " — statement written for CodeForge.",
            "mode": "FUNCTION",
            "functionSpec": spec,
            "examples": examples,
            "timeLimitMs": 2000,
            "memoryLimitKb": 262144,
            "referenceLanguage": "PYTHON",
            "referenceCode": p["ref"],
            "testCases": tests,
        })
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "problems": out}, f, ensure_ascii=False)
    total = sum(len(p["testCases"]) for p in out)
    size = os.path.getsize(OUT)
    print(f"wrote {len(out)} problems, {total} tests, {size / 1e6:.1f} MB -> {OUT}")


if __name__ == "__main__":
    build()
