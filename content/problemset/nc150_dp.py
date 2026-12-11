"""
NeetCode 150: 1-D and 2-D dynamic programming problems.

Statements are original CodeForge writing; the problems themselves are the
well-known tasks listed in the NeetCode 150 (metadata: content/vendor, MIT).
"""
from cf import problem, fn, ints, word

INT_MAX = 2**31 - 1


# ---------------------------------------------------------------------------
# Generator helpers (some compute answers only to keep them inside 32-bit int)
# ---------------------------------------------------------------------------
def _decode_count(s):
    prev2, prev1 = 1, (1 if s[0] != "0" else 0)
    for i in range(1, len(s)):
        cur = prev1 if s[i] != "0" else 0
        if 10 <= int(s[i - 1:i + 1]) <= 26:
            cur += prev2
        prev2, prev1 = prev1, cur
    return prev1


def _decode_cases(rng):
    cases = [["0"], ["10"], ["27"], ["100"], ["2101"], ["0" + "1" * 20], ["1" * 45], ["10" * 50], ["9" * 100]]
    for n, alphabet in [(60, "1234567890"), (100, "1234567890"), (100, "12345670"), (100, "122634")]:
        while True:
            s = word(rng, n, alphabet)
            if _decode_count(s) <= INT_MAX and s[0] != "0":
                break
        cases.append([s])
    return cases


def _maxprod_array(rng, n, zero_p, big_p):
    arr, prod = [], 1
    for _ in range(n):
        r = rng.random()
        if r < zero_p:
            v = 0
        elif r < zero_p + big_p:
            v = rng.choice([-1, 1]) * rng.randint(2, 10)
        else:
            v = rng.choice([-1, 1])
        if v == 0:
            prod = 1
        else:
            if prod * abs(v) > INT_MAX:
                v = rng.choice([-1, 1])
            prod *= abs(v)
        arr.append(v)
    return arr


def _word_break_cases(rng):
    cases = [["a", ["a"]], ["ab", ["a"]], ["aaaaaaa", ["aaaa", "aaa"]], ["pinetree", ["pine", "tre", "pin", "et"]]]
    # exponential-backtracking killers
    cases.append(["a" * 299 + "b", ["a" * k for k in range(1, 21)]])
    cases.append(["a" * 300, ["a" * k for k in range(2, 21)] + ["b"]])
    cases.append([("ab" * 150)[:-1] + "c", ["a", "b", "ab", "ba", "aba", "bab", "abab"]])
    # random dictionaries
    for nwords, maxlen, alphabet, total in [(10, 4, "ab", 120), (200, 8, "abc", 300), (1000, 20, "abcde", 300)]:
        words = set()
        while len(words) < nwords:
            words.add(word(rng, rng.randint(1, maxlen), alphabet))
        words = sorted(words)
        rng.shuffle(words)
        s = ""
        while True:
            w = rng.choice(words)
            if len(s) + len(w) > total:
                break
            s += w
        cases.append([s, words])
        cases.append([s[:-1] + "z", words])
    return cases


def _unique_paths_count(m, n):
    from math import comb
    return comb(m + n - 2, m - 1)


def _unique_paths_cases(rng):
    cases = [[1, 1], [1, 100], [100, 1], [2, 100], [3, 100], [10, 10], [17, 17], [16, 18], [5, 60], [100, 5]]
    for m, n in cases:
        assert _unique_paths_count(m, n) <= 2 * 10**9, (m, n)
    return cases


def _change_count(amount, coins):
    dp = [0] * (amount + 1)
    dp[0] = 1
    for c in coins:
        for a in range(c, amount + 1):
            dp[a] += dp[a - c]
    return dp[amount]


def _coin_change_ii_cases(rng):
    cases = [[0, [7]], [3, [2]], [10, [10]], [1, [1, 2, 3]], [100, [1, 2, 5]]]
    for amount, k, lo in [(500, 20, 20), (5000, 60, 300), (5000, 300, 600), (4999, 150, 400)]:
        for _ in range(400):
            hi = min(amount, 5000)
            coins = rng.sample(range(min(lo, hi - k), hi + 1), k)
            count = _change_count(amount, sorted(coins))
            if 0 < count <= INT_MAX:
                break
            # Too many combinations: use larger coins. No combination at all: allow smaller coins.
            lo = min(lo + 40, hi - k) if count > INT_MAX else max(lo - 30, 1)
        else:
            raise RuntimeError(f"no valid coin set for amount={amount}")
        cases.append([amount, coins])
    cases.append([5000, list(range(4701, 5001))])
    return cases


def _target_sum_cases(rng):
    cases = [[[0], 0], [[5], -5], [[3], 4], [[0] * 20, 0], [[1] * 20, 0], [[1000], 1000], [[50] * 20, 1000]]
    for n in [10, 20, 20]:
        while True:
            nums = ints(rng, n, 0, 99)
            if sum(nums) <= 1000:
                break
        s = sum(nums)
        cases.append([nums, rng.randint(-s, s)])
        # target of the same parity as the sum, close to 0, usually many ways
        t = (s % 2) + 2 * rng.randint(-5, 5)
        cases.append([nums, t])
    return cases


def _interleave_cases(rng):
    cases = [["", "", ""], ["", "", "a"], ["a", "", "a"], ["", "b", "b"], ["ab", "cd", "acbd"], ["ab", "cd", "abdc"]]
    cases.append(["a" * 100, "a" * 100, "a" * 199 + "b"])
    cases.append(["a" * 99 + "b", "a" * 100, "a" * 200])
    for n1, n2 in [(10, 12), (100, 100), (100, 100), (60, 100)]:
        s1, s2 = word(rng, n1, "ab"), word(rng, n2, "ab")
        i = j = 0
        out = []
        while i < n1 or j < n2:
            if j == n2 or (i < n1 and rng.random() < 0.5):
                out.append(s1[i])
                i += 1
            else:
                out.append(s2[j])
                j += 1
        s3 = "".join(out)
        cases.append([s1, s2, s3])
    # perturbed (usually false)
    s1, s2 = word(rng, 100, "ab"), word(rng, 100, "ab")
    s3 = list(s1 + s2)
    rng.shuffle(s3)
    cases.append([s1, s2, "".join(s3)])
    return cases


def _lip_cases(rng):
    cases = [[[[7]]], [[list(range(200))]], [[[5] * 200 for _ in range(200)]]]
    cases.append([[[i + j for j in range(200)] for i in range(200)]])
    # snake of 10,000 strictly increasing cells inside a 50 x 200 block
    snake = []
    v = 0
    for i in range(50):
        row = list(range(v, v + 200))
        v += 200
        snake.append(row if i % 2 == 0 else row[::-1])
    cases.append([snake])
    cases.append([[ints(rng, 200, 0, INT_MAX) for _ in range(200)]])
    cases.append([[ints(rng, 150, 0, 3) for _ in range(120)]])
    cases.append([[ints(rng, 1, 0, 100) for _ in range(200)]])
    return cases


def _num_distinct_count(s, t):
    dp = [1] + [0] * len(t)
    for ch in s:
        for j in range(len(t), 0, -1):
            if t[j - 1] == ch:
                dp[j] += dp[j - 1]
    return dp[len(t)]


def _distinct_cases(rng):
    cases = [["a", "a"], ["a", "b"], ["ab", "abc"], ["aaa", "a"], ["abcabc", "abc"]]
    cases.append(["a" * 1000, "a" * 997])
    cases.append(["a" * 1000, "a" * 1000])
    for n, alphabet, L in [(1000, "abcdefghijklmnopqrstuvwxyz", 40), (1000, "abcdefgh", 120), (1000, "abcdefghijklmnopqrstuvwxyz", 400)]:
        s = word(rng, n, alphabet)
        while True:
            idx = sorted(rng.sample(range(n), L))
            t = "".join(s[i] for i in idx)
            c = _num_distinct_count(s, t)
            if c <= INT_MAX:
                break
            L += 20
        cases.append([s, t])
    cases.append([word(rng, 1000, "xyz"), word(rng, 1000, "xyz")])
    return cases


def _regex_match_sample(rng, p):
    out = []
    i = 0
    while i < len(p):
        c = p[i]
        star = i + 1 < len(p) and p[i + 1] == "*"
        k = rng.randint(0, 3) if star else 1
        for _ in range(k):
            out.append(rng.choice("ab") if c == "." else c)
        i += 2 if star else 1
    return "".join(out)


def _random_pattern(rng, n):
    p = ""
    while len(p) < n:
        c = rng.choice("ab.")
        if len(p) + 2 <= n and rng.random() < 0.5:
            p += c + "*"
        else:
            p += c
    return p


def _regex_cases(rng):
    cases = [["a", "."], ["a", "b*"], ["ab", ".*c"], ["aab", "d*a*b"], ["b", "a*b*a*"], ["ba", "a*b.*.a*"]]
    cases.append(["a" * 19 + "b", "a*" * 10])
    cases.append(["a" * 20, "a*" * 9 + "b"])
    cases.append(["ab" * 10, ".*" * 9 + "c"])
    for _ in range(4):
        while True:
            p = _random_pattern(rng, rng.randint(8, 20))
            s = _regex_match_sample(rng, p)
            if 1 <= len(s) <= 20:
                break
        cases.append([s, p])
        s2 = list(s)
        k = rng.randrange(len(s2))
        s2[k] = "a" if s2[k] == "b" else "b"
        cases.append(["".join(s2), p])
    return cases


PROBLEMS = [
    problem(
        slug="climbing-stairs",
        title="Climbing Stairs",
        difficulty="EASY",
        topics=["dynamic-programming"],
        tags=["dp", "fibonacci"],
        statement="""
A staircase has `n` steps. Starting below the first step, each move takes you up either **one** or **two** steps.

Return how many different sequences of moves bring you exactly to the top step.
""",
        constraints="- `1 <= n <= 45`",
        hints=["The final move onto step n came from step n-1 or from step n-2.", "So ways(n) = ways(n-1) + ways(n-2). Store results instead of recomputing them."],
        editorial="Let `ways(i)` be the number of move sequences that end on step `i`. The last move is a 1 or a 2, so `ways(i) = ways(i-1) + ways(i-2)` with `ways(0) = ways(1) = 1`. Iterate upward keeping only the last two values: O(n) time, O(1) space. Plain recursion without memoization is exponential.",
        signature=fn("climbStairs", [("n", "int")], "int"),
        samples=[([4], "Five sequences: 1+1+1+1, 1+1+2, 1+2+1, 2+1+1, 2+2."), ([1], "Only a single one-step move.")],
        hidden=lambda rng: [[2], [3], [5], [10], [20], [33], [44], [45]],
        reference='''
class Solution:
    def climbStairs(self, n: int) -> int:
        a, b = 1, 1
        for _ in range(n - 1):
            a, b = b, a + b
        return b
''',
    ),
    problem(
        slug="min-cost-climbing-stairs",
        title="Min Cost Climbing Stairs",
        difficulty="EASY",
        topics=["dynamic-programming"],
        tags=["dp", "array"],
        statement="""
Step `i` of a staircase charges a toll of `cost[i]` when you stand on it. You may begin on step `0` or on step `1`, and after paying the toll of the current step you move up one or two steps.

The top lies just past the last step (index `cost.length`). Return the smallest total toll needed to reach the top.
""",
        constraints="- `2 <= cost.length <= 1000`\n- `0 <= cost[i] <= 999`",
        hints=["What is the cheapest way to arrive at step i?", "Arriving at i costs min(best(i-1) + cost[i-1], best(i-2) + cost[i-2])."],
        editorial="Define `best[i]` = minimum toll paid before standing on step `i`; `best[0] = best[1] = 0` and `best[i] = min(best[i-1] + cost[i-1], best[i-2] + cost[i-2])`. The answer is `best[n]`. Two rolling variables suffice: O(n) time, O(1) space.",
        signature=fn("minCostClimbingStairs", [("cost", "int[]")], "int"),
        samples=[([[5, 20, 8]], "Start on step 0 (5), jump to step 2 (8), then to the top: 13."), ([[3, 3, 3, 3]], "Pay steps 1 and 3: 6.")],
        hidden=lambda rng: [[[0, 0]], [[1, 100]], [[100, 1]], [ints(rng, 10, 0, 999)], [ints(rng, 1000, 0, 999)], [[999] * 1000], [[0] * 1000], [ints(rng, 999, 0, 20)]],
        reference='''
class Solution:
    def minCostClimbingStairs(self, cost: List[int]) -> int:
        a = b = 0
        for i in range(2, len(cost) + 1):
            a, b = b, min(b + cost[i - 1], a + cost[i - 2])
        return b
''',
    ),
    problem(
        slug="house-robber",
        title="House Robber",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "array"],
        statement="""
Houses stand in a row and house `i` holds `nums[i]` coins. You want to collect coins, but taking from two **adjacent** houses triggers an alarm.

Return the largest number of coins you can collect without ever taking from two neighbouring houses.
""",
        constraints="- `1 <= nums.length <= 100`\n- `0 <= nums[i] <= 400`",
        hints=["For each house, either skip it or take it and skip its left neighbour.", "best(i) = max(best(i-1), best(i-2) + nums[i])."],
        editorial="Scan left to right holding the best total for the prefix ending one and two houses back. For each house, `cur = max(prev1, prev2 + nums[i])`. O(n) time, O(1) space.",
        signature=fn("rob", [("nums", "int[]")], "int"),
        samples=[([[4, 1, 2, 7]], "Take houses 0 and 3: 4 + 7 = 11."), ([[5]], "A single house.")],
        hidden=lambda rng: [[[0]], [[3, 9]], [[9, 3]], [[2, 1, 1, 2]], [ints(rng, 15, 0, 400)], [ints(rng, 100, 0, 400)], [[400] * 100], [[0] * 100], [[1, 400] * 50]],
        reference='''
class Solution:
    def rob(self, nums: List[int]) -> int:
        a = b = 0
        for x in nums:
            a, b = b, max(b, a + x)
        return b
''',
    ),
    problem(
        slug="house-robber-ii",
        title="House Robber II",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "array"],
        statement="""
This time the houses are arranged in a **circle**: house `0` and house `nums.length - 1` are neighbours too. House `i` holds `nums[i]` coins, and taking from any two adjacent houses sets off an alarm.

Return the largest number of coins you can collect safely.
""",
        constraints="- `1 <= nums.length <= 100`\n- `0 <= nums[i] <= 1000`",
        hints=["The first and last house can never both be taken.", "Solve the straight-line version twice: once without the first house, once without the last."],
        editorial="Any valid choice omits house 0 or house n-1. Run the linear robber DP on `nums[1:]` and on `nums[:-1]` and take the larger result (handle n = 1 separately). O(n) time, O(1) space.",
        signature=fn("rob", [("nums", "int[]")], "int"),
        samples=[([[4, 1, 2, 7]], "Houses 0 and 3 touch, so the best is 1 + 7 = 8."), ([[7]], "A single house can be taken.")],
        hidden=lambda rng: [[[0]], [[3, 9]], [[5, 5, 5]], [[1, 3, 2, 1]], [ints(rng, 15, 0, 1000)], [ints(rng, 100, 0, 1000)], [[1000] * 100], [[1000] * 99], [[0] * 100]],
        reference='''
class Solution:
    def rob(self, nums: List[int]) -> int:
        def line(arr):
            a = b = 0
            for x in arr:
                a, b = b, max(b, a + x)
            return b
        if len(nums) == 1:
            return nums[0]
        return max(line(nums[1:]), line(nums[:-1]))
''',
    ),
    problem(
        slug="longest-palindromic-substring",
        title="Longest Palindromic Substring",
        difficulty="MEDIUM",
        topics=["dynamic-programming", "two-pointers"],
        tags=["dp", "string", "expand-around-center"],
        statement="""
Given a string `s`, return a contiguous substring of `s` that reads the same forwards and backwards and is as long as possible.

If several palindromic substrings share the maximum length, any one of them is accepted.
""",
        constraints="- `1 <= s.length <= 1000`\n- `s` consists only of English letters and digits.",
        hints=["Every palindrome has a centre: a single character or a gap between two characters.", "Expand outward from each of the 2n-1 centres while the ends match."],
        editorial="For each of the `2n - 1` centres, grow a window outward while `s[l] == s[r]`, and remember the longest window seen. Each expansion is O(n), so the total is O(n^2) time with O(1) extra space. A 2-D DP table (`pal[i][j]`) also works in O(n^2), and Manacher's algorithm achieves O(n).",
        signature=fn("longestPalindrome", [("s", "string")], "string"),
        checker="SPECIAL",
        special_judge="longest-palindromic-substring",
        samples=[(["xabacd"], "\"aba\" is the longest palindrome."), (["noon7"], "\"noon\" has length 4.")],
        hidden=lambda rng: [["q"], ["ab"], ["Aa"], ["a" * 1000], [word(rng, 1000, "ab")], [word(rng, 1000)],
                            [word(rng, 300) + "x9" + "racecar" * 20 + "9x" + word(rng, 400)], [word(rng, 1000, "abc0123456789")], [("ab" * 500)]],
        reference='''
class Solution:
    def longestPalindrome(self, s: str) -> str:
        n = len(s)
        best_l, best_r = 0, 0
        for c in range(2 * n - 1):
            l, r = c // 2, (c + 1) // 2
            while l >= 0 and r < n and s[l] == s[r]:
                l -= 1
                r += 1
            if r - l - 1 > best_r - best_l:
                best_l, best_r = l + 1, r
        return s[best_l:best_r] if best_r > best_l else s[0]
''',
    ),
    problem(
        slug="palindromic-substrings",
        title="Palindromic Substrings",
        difficulty="MEDIUM",
        topics=["dynamic-programming", "two-pointers"],
        tags=["dp", "string", "expand-around-center"],
        statement="""
Given a string `s`, count how many of its substrings are palindromes.

Substrings are identified by their start and end positions, so equal text found at different positions is counted separately.
""",
        constraints="- `1 <= s.length <= 1000`\n- `s` consists of lowercase English letters.",
        hints=["Each palindromic substring has exactly one centre.", "Expand from every centre and count each successful step."],
        editorial="Expand around each of the `2n - 1` centres; every time the window grows while still a palindrome, it is one more palindromic substring. O(n^2) time, O(1) space.",
        signature=fn("countSubstrings", [("s", "string")], "int"),
        samples=[(["xyx"], "x, y, x and xyx: 4 palindromes."), (["bbb"], "Three single letters, two \"bb\", one \"bbb\": 6.")],
        hidden=lambda rng: [["z"], ["ab"], ["a" * 1000], [word(rng, 1000, "ab")], [word(rng, 1000)], [word(rng, 50, "a")], [("abc" * 333)], [word(rng, 999, "aab")]],
        reference='''
class Solution:
    def countSubstrings(self, s: str) -> int:
        n = len(s)
        total = 0
        for c in range(2 * n - 1):
            l, r = c // 2, (c + 1) // 2
            while l >= 0 and r < n and s[l] == s[r]:
                total += 1
                l -= 1
                r += 1
        return total
''',
    ),
    problem(
        slug="decode-ways",
        title="Decode Ways",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "string"],
        statement="""
A message of capital letters was encoded by replacing each letter with its position in the alphabet: `A -> "1"`, `B -> "2"`, …, `Z -> "26"`, and concatenating the results.

Given the digit string `s`, return how many different letter messages could have produced it. A code may not have a leading zero, so `"05"` is not a valid code, and `"0"` on its own maps to nothing. If no message fits, return `0`.
""",
        constraints="- `1 <= s.length <= 100`\n- `s` contains only digits and may start with `0`.\n- The answer fits in a 32-bit signed integer.",
        hints=["The last letter used either one digit or two digits.", "ways(i) = (s[i-1] != '0' ? ways(i-1) : 0) + (10 <= s[i-2..i-1] <= 26 ? ways(i-2) : 0)."],
        editorial="Let `ways[i]` be the number of decodings of the first `i` digits; `ways[0] = 1`. A single digit `1–9` extends `ways[i-1]`; a pair between `10` and `26` extends `ways[i-2]`. Keep two rolling values: O(n) time, O(1) space.",
        signature=fn("numDecodings", [("s", "string")], "int"),
        samples=[(["123"], "ABC, AW or LC: 3 ways."), (["301"], "\"30\" and \"01\" are both invalid, so 0.")],
        hidden=_decode_cases,
        reference='''
class Solution:
    def numDecodings(self, s: str) -> int:
        prev2, prev1 = 1, 1 if s[0] != "0" else 0
        for i in range(1, len(s)):
            cur = prev1 if s[i] != "0" else 0
            if s[i - 1] == "1" or (s[i - 1] == "2" and s[i] <= "6"):
                cur += prev2
            prev2, prev1 = prev1, cur
        return prev1
''',
    ),
    problem(
        slug="coin-change",
        title="Coin Change",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "unbounded-knapsack", "bfs"],
        statement="""
You have an unlimited supply of coins of each denomination in `coins`. Return the fewest coins whose values add up to exactly `amount`, or `-1` if that sum cannot be formed.
""",
        constraints="- `1 <= coins.length <= 12`\n- `1 <= coins[i] <= 2^31 - 1`\n- `0 <= amount <= 10^4`",
        hints=["Let best[a] be the fewest coins summing to a.", "best[a] = 1 + min over coins c <= a of best[a - c]."],
        editorial="Bottom-up DP over amounts `0..amount`: `best[0] = 0`, and `best[a] = min(best[a - c] + 1)` across coins `c <= a`. Unreachable amounts stay at infinity. O(amount * coins) time, O(amount) space. A BFS over amounts gives the same result.",
        signature=fn("coinChange", [("coins", "int[]"), ("amount", "int")], "int"),
        samples=[([[2, 5, 10], 18], "10 + 2 + 2 + 2 + 2 uses 5 coins, and no 4 coins reach 18."), ([[4], 6], "Only multiples of 4 are reachable: -1.")],
        hidden=lambda rng: [[[1], 0], [[7], 0], [[2147483647], 2], [[3, 7], 1], [[1, 2, 5], 10000], [[171, 397, 89, 412], 6311],
                            [[9973, 9967], 10000], [ints(rng, 12, 1, 10000), 10000], [[2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24], 9999],
                            [[7919, 104, 37, 2], 9998]],
        reference='''
class Solution:
    def coinChange(self, coins: List[int], amount: int) -> int:
        INF = amount + 1
        best = [0] + [INF] * amount
        for a in range(1, amount + 1):
            m = INF
            for c in coins:
                if c <= a and best[a - c] + 1 < m:
                    m = best[a - c] + 1
            best[a] = m
        return best[amount] if best[amount] <= amount else -1
''',
    ),
    problem(
        slug="maximum-product-subarray",
        title="Maximum Product Subarray",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "array"],
        statement="""
Given an integer array `nums`, find the non-empty contiguous subarray whose elements have the largest product, and return that product.

Every subarray's product is guaranteed to fit in a 32-bit signed integer.
""",
        constraints="- `1 <= nums.length <= 2 * 10^4`\n- `-10 <= nums[i] <= 10`\n- The product of any subarray fits in a 32-bit signed integer.",
        hints=["A negative number turns the smallest product into the largest.", "Track both the maximum and minimum product of a subarray ending at each index."],
        editorial="For each index keep `hi` and `lo`, the largest and smallest products of a subarray ending there. With `x = nums[i]`, the new values are the max and min of `x`, `hi * x` and `lo * x`. The answer is the largest `hi` ever seen. O(n) time, O(1) space.",
        signature=fn("maxProduct", [("nums", "int[]")], "int"),
        samples=[([[3, -1, 4, 2]], "The subarray [4, 2] has product 8."), ([[-3, 0, -2, -4]], "[-2, -4] gives 8.")],
        hidden=lambda rng: [[[-7]], [[0]], [[-2, 0]], [[-10] * 9], [[2, -5, -2, -4, 3]], [_maxprod_array(rng, 50, 0.1, 0.3)],
                            [_maxprod_array(rng, 20000, 0.0005, 0.02)], [_maxprod_array(rng, 20000, 0.0, 0.01)], [_maxprod_array(rng, 20000, 0.3, 0.2)],
                            [[-1] * 20000]],
        reference='''
class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        best = hi = lo = nums[0]
        for x in nums[1:]:
            a, b = hi * x, lo * x
            hi = max(x, a, b)
            lo = min(x, a, b)
            if hi > best:
                best = hi
        return best
''',
    ),
    problem(
        slug="word-break",
        title="Word Break",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "string", "hash-set"],
        statement="""
Given a string `s` and a list of distinct words `wordDict`, decide whether `s` can be cut into one or more pieces so that every piece is a word from `wordDict`.

A dictionary word may be used any number of times.
""",
        constraints="- `1 <= s.length <= 300`\n- `1 <= wordDict.length <= 1000`\n- `1 <= wordDict[i].length <= 20`\n- `s` and every word consist of lowercase English letters.\n- All words in `wordDict` are distinct.",
        hints=["Define ok[i]: can the prefix of length i be split?", "ok[i] is true if some word w ends at i and ok[i - len(w)] is true. Without memoization the search can blow up exponentially."],
        editorial="Let `ok[0] = true`. For each end position `i`, try every word length `L` present in the dictionary: if `ok[i - L]` and `s[i-L:i]` is in the word set, set `ok[i] = true`. With at most 20 distinct lengths this is O(n * 20 * 20) time. Plain recursive backtracking without caching revisits the same suffix exponentially many times.",
        signature=fn("wordBreak", [("s", "string"), ("wordDict", "list<string>")], "boolean"),
        samples=[(["redbluered", ["red", "blue"]], "red + blue + red."), (["greenery", ["green", "very", "ery"]], "green + ery; \"very\" is not needed."), (["moonlit", ["moon", "lite"]], "\"lit\" is not a word: false.")],
        hidden=_word_break_cases,
        reference='''
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        words = set(wordDict)
        lengths = sorted({len(w) for w in words})
        n = len(s)
        ok = [False] * (n + 1)
        ok[0] = True
        for i in range(1, n + 1):
            for L in lengths:
                if L > i:
                    break
                if ok[i - L] and s[i - L:i] in words:
                    ok[i] = True
                    break
        return ok[n]
''',
    ),
    problem(
        slug="longest-increasing-subsequence",
        title="Longest Increasing Subsequence",
        difficulty="MEDIUM",
        topics=["dynamic-programming", "binary-search"],
        tags=["dp", "binary-search", "patience-sorting"],
        statement="""
Given an integer array `nums`, return the length of its longest **strictly increasing subsequence**.

A subsequence keeps the original order of the elements it uses but may skip any of them.
""",
        constraints="- `1 <= nums.length <= 2500`\n- `-10^4 <= nums[i] <= 10^4`",
        hints=["O(n^2): lis[i] = 1 + max lis[j] over j < i with nums[j] < nums[i].", "O(n log n): keep tails[k] = smallest tail of an increasing subsequence of length k+1 and binary-search into it."],
        editorial="Maintain `tails`, where `tails[k]` is the smallest possible last value of a strictly increasing subsequence of length `k + 1`; it stays sorted. For each `x`, find the first tail `>= x` with binary search and replace it (or append `x`). The answer is `len(tails)`. O(n log n) time. The O(n^2) DP is also fine at this size.",
        signature=fn("lengthOfLIS", [("nums", "int[]")], "int"),
        samples=[([[4, 1, 5, 2, 6, 3, 7]], "1, 2, 3, 7 (or 4, 5, 6, 7) has length 4."), ([[5, 5, 5]], "Equal values are not strictly increasing: 1.")],
        hidden=lambda rng: [[[0]], [[2, 1]], [list(range(2500))], [list(range(2500, 0, -1))], [[7] * 2500], [ints(rng, 20, -10, 10)],
                            [ints(rng, 2500, -10000, 10000)], [ints(rng, 2500, 0, 5)], [[i // 2 for i in range(2500)]]],
        reference='''
from bisect import bisect_left

class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        tails = []
        for x in nums:
            k = bisect_left(tails, x)
            if k == len(tails):
                tails.append(x)
            else:
                tails[k] = x
        return len(tails)
''',
    ),
    problem(
        slug="partition-equal-subset-sum",
        title="Partition Equal Subset Sum",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "knapsack", "bitset"],
        statement="""
Given an array `nums` of positive integers, decide whether its elements can be split into two groups whose sums are equal. Every element must go into exactly one group.
""",
        constraints="- `1 <= nums.length <= 200`\n- `1 <= nums[i] <= 100`",
        hints=["An odd total can never be split evenly.", "Otherwise ask whether some subset sums to exactly half the total (0/1 knapsack)."],
        editorial="If the total is odd, return false. Otherwise compute the set of reachable subset sums up to `total / 2`, processing each number once and iterating sums downward (or with a bitset: `reach |= reach << x`). Return whether `total / 2` is reachable. O(n * total) time.",
        signature=fn("canPartition", [("nums", "int[]")], "boolean"),
        samples=[([[3, 1, 4, 2]], "{3, 2} and {1, 4} both sum to 5."), ([[1, 2, 5]], "Total 8, but no subset sums to 4.")],
        hidden=lambda rng: [[[1]], [[2, 2]], [[1, 3]], [[100] * 199 + [2]], [[100] * 200], [ints(rng, 200, 1, 100)], [ints(rng, 200, 1, 100)],
                            [[2 * x for x in ints(rng, 199, 1, 50)] + [1]], [ints(rng, 30, 50, 100)], [[1] * 199 + [100]]],
        reference='''
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        half = total // 2
        reach = 1
        for x in nums:
            reach |= reach << x
        return (reach >> half) & 1 == 1
''',
    ),
    problem(
        slug="unique-paths",
        title="Unique Paths",
        difficulty="MEDIUM",
        topics=["dynamic-programming", "math-geometry"],
        tags=["dp", "combinatorics", "grid"],
        statement="""
A robot stands in the top-left cell of an `m x n` grid and wants to reach the bottom-right cell. On each move it goes exactly one cell **right** or one cell **down**.

Return the number of distinct routes it can take.
""",
        constraints="- `1 <= m, n <= 100`\n- The answer is at most `2 * 10^9`.",
        hints=["Cells in the first row or first column have exactly one route.", "Every other cell is reached from above or from the left."],
        editorial="`paths[r][c] = paths[r-1][c] + paths[r][c-1]`, with 1s along the top row and left column. A single row array updated in place is enough: O(m * n) time, O(n) space. Equivalently the answer is the binomial coefficient C(m + n - 2, m - 1).",
        signature=fn("uniquePaths", [("m", "int"), ("n", "int")], "int"),
        samples=[([3, 4], "C(5, 2) = 10 routes."), ([4, 4], "C(6, 3) = 20 routes.")],
        hidden=_unique_paths_cases,
        reference='''
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        row = [1] * n
        for _ in range(1, m):
            for c in range(1, n):
                row[c] += row[c - 1]
        return row[-1]
''',
    ),
    problem(
        slug="longest-common-subsequence",
        title="Longest Common Subsequence",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "string"],
        statement="""
Given two strings `text1` and `text2`, return the length of the longest string that is a subsequence of both, or `0` if they share no characters.

A subsequence is formed by deleting zero or more characters without reordering the rest.
""",
        constraints="- `1 <= text1.length, text2.length <= 1000`\n- Both strings consist of lowercase English letters.",
        hints=["Compare the last characters of the two prefixes.", "If they match, extend the answer for both shorter prefixes; otherwise drop one character from either string and take the better result."],
        editorial="`L[i][j]` is the LCS length of `text1[:i]` and `text2[:j]`. If `text1[i-1] == text2[j-1]`, `L[i][j] = L[i-1][j-1] + 1`; otherwise `max(L[i-1][j], L[i][j-1])`. Keep only the previous row: O(n * m) time, O(m) space.",
        signature=fn("longestCommonSubsequence", [("text1", "string"), ("text2", "string")], "int"),
        samples=[(["carpet", "cartel"], "\"caret\" has length 5."), (["xyz", "abc"], "Nothing in common: 0.")],
        hidden=lambda rng: [["a", "a"], ["a", "b"], ["abc", "abc"], [word(rng, 1000), word(rng, 1000)], [word(rng, 1000, "ab"), word(rng, 1000, "ab")],
                            ["a" * 1000, "a" * 1000], ["a" * 1000, "b" * 1000], [word(rng, 1000, "abcd"), word(rng, 30, "abcd")], [word(rng, 7), word(rng, 1000)]],
        reference='''
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        m = len(text2)
        prev = [0] * (m + 1)
        for ch in text1:
            cur = [0] * (m + 1)
            for j in range(m):
                if text2[j] == ch:
                    cur[j + 1] = prev[j] + 1
                else:
                    a, b = prev[j + 1], cur[j]
                    cur[j + 1] = a if a > b else b
            prev = cur
        return prev[m]
''',
    ),
    problem(
        slug="best-time-to-buy-and-sell-stock-with-cooldown",
        title="Best Time to Buy and Sell Stock with Cooldown",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "state-machine"],
        statement="""
`prices[i]` is the price of a stock on day `i`. You may complete as many buy-then-sell transactions as you like, subject to two rules:

- You hold at most one share at a time, so you must sell before buying again.
- The day after any sale is a **cooldown** day on which you cannot buy.

Return the maximum total profit you can make.
""",
        constraints="- `1 <= prices.length <= 5000`\n- `0 <= prices[i] <= 1000`",
        hints=["At the end of each day you are in one of three states: holding, just sold, or resting without a share.", "Write each state's best profit in terms of yesterday's states."],
        editorial="Track `hold` (own a share), `sold` (sold today) and `rest` (no share, free to buy). Each day: `hold' = max(hold, rest - p)`, `sold' = hold + p`, `rest' = max(rest, sold)`. The answer is `max(sold, rest)`. O(n) time, O(1) space.",
        signature=fn("maxProfit", [("prices", "int[]")], "int"),
        samples=[([[1, 5, 2, 3, 0, 4]], "Buy at 1, sell at 5, rest on the cooldown day, then buy at 0 and sell at 4: 4 + 4 = 8."), ([[9, 7, 3]], "Prices only fall: 0.")],
        hidden=lambda rng: [[[5]], [[1, 2]], [[3, 1, 4, 0, 2]], [list(range(5000))], [list(range(5000, 0, -1))], [ints(rng, 20, 0, 10)],
                            [ints(rng, 5000, 0, 1000)], [[0, 1000] * 2500], [[1000] * 5000]],
        reference='''
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        hold, sold, rest = float("-inf"), 0, 0
        for p in prices:
            hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
        return max(sold, rest)
''',
    ),
    problem(
        slug="coin-change-ii",
        title="Coin Change II",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "unbounded-knapsack"],
        statement="""
Given an `amount` and a list of distinct coin denominations `coins`, each available in unlimited quantity, return the number of different **combinations** of coins that add up to exactly `amount`.

Combinations ignore order: `2 + 3` and `3 + 2` are the same combination. If the amount cannot be formed, return `0`.
""",
        constraints="- `0 <= amount <= 5000`\n- `1 <= coins.length <= 300`\n- `1 <= coins[i] <= 5000`\n- All coin values are distinct.\n- The answer fits in a 32-bit signed integer.",
        hints=["To avoid counting orderings, decide how many coins of the first denomination to use, then the second, and so on.", "Loop over coins in the outer loop and amounts in the inner loop."],
        editorial="`ways[0] = 1`. For each coin `c` (outer loop) and each amount `a` from `c` to `amount` (inner loop), add `ways[a - c]` to `ways[a]`. Because coins are introduced one at a time, each combination is counted once, in non-decreasing coin order. O(amount * coins) time, O(amount) space.",
        signature=fn("change", [("amount", "int"), ("coins", "int[]")], "int"),
        samples=[([6, [1, 3]], "1x6, 1x3+3, 3+3: three combinations."), ([7, [4, 6]], "7 cannot be formed: 0.")],
        hidden=_coin_change_ii_cases,
        reference='''
class Solution:
    def change(self, amount: int, coins: List[int]) -> int:
        ways = [0] * (amount + 1)
        ways[0] = 1
        for c in coins:
            for a in range(c, amount + 1):
                ways[a] += ways[a - c]
        return ways[amount]
''',
    ),
    problem(
        slug="target-sum",
        title="Target Sum",
        difficulty="MEDIUM",
        topics=["dynamic-programming", "backtracking"],
        tags=["dp", "knapsack"],
        statement="""
Given an integer array `nums` and an integer `target`, place either a `+` or a `-` in front of every element and evaluate the resulting expression.

Return how many of the `2^n` sign assignments evaluate to exactly `target`. Assignments that differ at any position are counted separately, even if the elements there are equal (including zeros).
""",
        constraints="- `1 <= nums.length <= 20`\n- `0 <= nums[i] <= 1000`\n- `0 <= sum(nums) <= 1000`\n- `-1000 <= target <= 1000`",
        hints=["Track how many ways each partial sum can be reached after processing a prefix.", "Alternatively: the plus-group must sum to (total + target) / 2, a subset-count problem."],
        editorial="Keep a map from reachable sum to number of ways. For each number `x`, every sum `s` contributes to `s + x` and `s - x`. After all numbers, read the count for `target`. Since sums lie in `[-1000, 1000]`, this is O(n * total) time. The subset-sum reformulation `(total + target) / 2` gives a 1-D knapsack count.",
        signature=fn("findTargetSumWays", [("nums", "int[]"), ("target", "int")], "int"),
        samples=[([[2, 2, 1], 3], "+2 +2 -1 = 3. No other assignment works: 1."), ([[1, 1, 1, 1], 0], "Choose which two get a minus: 6 ways.")],
        hidden=_target_sum_cases,
        reference='''
from collections import defaultdict

class Solution:
    def findTargetSumWays(self, nums: List[int], target: int) -> int:
        ways = {0: 1}
        for x in nums:
            nxt = defaultdict(int)
            for s, c in ways.items():
                nxt[s + x] += c
                nxt[s - x] += c
            ways = nxt
        return ways.get(target, 0)
''',
    ),
    problem(
        slug="interleaving-string",
        title="Interleaving String",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "string"],
        statement="""
Given strings `s1`, `s2` and `s3`, decide whether `s3` can be formed by **interleaving** `s1` and `s2`: splitting `s3`'s characters into two subsequences, one spelling `s1` and the other spelling `s2`, with every character of `s3` used exactly once.
""",
        constraints="- `0 <= s1.length, s2.length <= 100`\n- `0 <= s3.length <= 200`\n- All strings consist of lowercase English letters.",
        hints=["If lengths don't add up, the answer is immediately false.", "ok[i][j]: can the first i chars of s1 and first j chars of s2 form the first i+j chars of s3?"],
        editorial="`ok[i][j]` is true when `ok[i-1][j]` and `s1[i-1] == s3[i+j-1]`, or `ok[i][j-1]` and `s2[j-1] == s3[i+j-1]`; `ok[0][0] = true`. Fill row by row with a 1-D array. O(|s1| * |s2|) time. Unmemoized backtracking explodes on inputs with many equal characters.",
        signature=fn("isInterleave", [("s1", "string"), ("s2", "string"), ("s3", "string")], "boolean"),
        samples=[(["ab", "xy", "axyb"], "a from s1, x and y from s2, b from s1."), (["ab", "xy", "ayxb"], "y would have to come before x: false.")],
        hidden=_interleave_cases,
        reference='''
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        n, m = len(s1), len(s2)
        if n + m != len(s3):
            return False
        ok = [False] * (m + 1)
        for i in range(n + 1):
            for j in range(m + 1):
                if i == 0 and j == 0:
                    ok[0] = True
                    continue
                v = False
                if i > 0 and ok[j] and s1[i - 1] == s3[i + j - 1]:
                    v = True
                if not v and j > 0 and ok[j - 1] and s2[j - 1] == s3[i + j - 1]:
                    v = True
                ok[j] = v
        return ok[m]
''',
    ),
    problem(
        slug="longest-increasing-path-in-a-matrix",
        title="Longest Increasing Path in a Matrix",
        difficulty="HARD",
        topics=["dynamic-programming", "graphs"],
        tags=["dp", "memoization", "topological-sort", "dfs"],
        statement="""
Given an `m x n` integer `matrix`, find the longest path that moves between horizontally or vertically adjacent cells and whose values **strictly increase** at every step. Diagonal moves and leaving the grid are not allowed.

Return the number of cells on that path.
""",
        constraints="- `1 <= m, n <= 200`\n- `0 <= matrix[i][j] <= 2^31 - 1`\n- Tests keep the longest path at most `10^4` cells, so recursion depth stays moderate.",
        hints=["Because values strictly increase, a path can never revisit a cell: the moves form a DAG.", "Memoize the longest path starting at each cell, or process cells from largest value to smallest."],
        editorial="Let `best(r, c)` be the longest increasing path starting at `(r, c)`: `1 + max best(neighbour)` over neighbours with a larger value. Memoized DFS computes each cell once. To avoid deep recursion, sort cells by value in decreasing order and fill `best` iteratively. O(mn log(mn)) with sorting, O(mn) with DFS/topological order.",
        signature=fn("longestIncreasingPath", [("matrix", "int[][]")], "int"),
        samples=[([[[1, 2, 3], [8, 9, 4], [7, 6, 5]]], "The spiral 1 → 2 → … → 9 uses all 9 cells."), ([[[4, 4], [4, 4]]], "No strict increase is possible: 1.")],
        hidden=_lip_cases,
        reference='''
class Solution:
    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:
        m, n = len(matrix), len(matrix[0])
        cells = sorted(((matrix[r][c], r, c) for r in range(m) for c in range(n)), reverse=True)
        best = [[1] * n for _ in range(m)]
        ans = 1
        for v, r, c in cells:
            b = 1
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < m and 0 <= cc < n and matrix[rr][cc] > v and best[rr][cc] + 1 > b:
                    b = best[rr][cc] + 1
            best[r][c] = b
            if b > ans:
                ans = b
        return ans
''',
    ),
    problem(
        slug="distinct-subsequences",
        title="Distinct Subsequences",
        difficulty="HARD",
        topics=["dynamic-programming"],
        tags=["dp", "string"],
        statement="""
Given strings `s` and `t`, count the number of ways to choose positions in `s` (keeping their order) whose characters spell exactly `t`. Two ways differ if they use a different set of positions.
""",
        constraints="- `1 <= s.length, t.length <= 1000`\n- `s` and `t` consist of English letters.\n- The answer fits in a 32-bit signed integer.",
        hints=["Let ways[i][j] count the ways to spell t[:j] using s[:i].", "Character s[i-1] is either skipped, or (if it equals t[j-1]) used as the last character."],
        editorial="`ways[i][j] = ways[i-1][j] + (s[i-1] == t[j-1] ? ways[i-1][j-1] : 0)` with `ways[i][0] = 1`. With one array iterated over `j` from high to low, this is O(|s| * |t|) time and O(|t|) space. Intermediate counts for shorter prefixes of `t` can exceed 32 bits even though the final answer does not; arithmetic modulo 2^32 still yields the exact final answer.",
        signature=fn("numDistinct", [("s", "string"), ("t", "string")], "int"),
        samples=[(["banana", "ban"], "The b, then an a followed later by an n: (a1, n2), (a1, n4) or (a3, n4), so 3 ways."), (["aab", "ab"], "Either a, followed by the b: 2.")],
        hidden=_distinct_cases,
        reference='''
class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        m = len(t)
        if m > len(s):
            return 0
        MASK = (1 << 32) - 1  # the final answer fits; intermediates may not
        ways = [1] + [0] * m
        pos = {}
        for j in range(m - 1, -1, -1):
            pos.setdefault(t[j], []).append(j + 1)
        for ch in s:
            for j in pos.get(ch, ()):
                ways[j] = (ways[j] + ways[j - 1]) & MASK
        return ways[m]
''',
    ),
    problem(
        slug="edit-distance",
        title="Edit Distance",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "string", "levenshtein"],
        statement="""
Given two strings `word1` and `word2`, return the minimum number of single-character operations needed to turn `word1` into `word2`. The allowed operations are:

- insert one character,
- delete one character,
- replace one character with another.
""",
        constraints="- `0 <= word1.length, word2.length <= 500`\n- Both strings consist of lowercase English letters.",
        hints=["Compare the last characters of the two prefixes.", "If they differ, the last operation was an insert, a delete or a replace; take the cheapest."],
        editorial="`D[i][j]` is the distance between `word1[:i]` and `word2[:j]`; `D[i][0] = i`, `D[0][j] = j`. If the last characters match, `D[i][j] = D[i-1][j-1]`; otherwise `1 + min(D[i-1][j], D[i][j-1], D[i-1][j-1])`. Keep one row: O(nm) time, O(m) space.",
        signature=fn("minDistance", [("word1", "string"), ("word2", "string")], "int"),
        samples=[(["sunday", "saturday"], "Insert a, insert t, replace n with r: 3."), (["", "abc"], "Insert three characters.")],
        hidden=lambda rng: [["", ""], ["a", ""], ["a", "a"], ["ab", "ba"], [word(rng, 500), word(rng, 500)], [word(rng, 500, "ab"), word(rng, 500, "ab")],
                            ["a" * 500, "b" * 500], ["a" * 500, ""], [word(rng, 500, "abc"), word(rng, 20, "abc")], [word(rng, 499), word(rng, 498)]],
        reference='''
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        m = len(word2)
        prev = list(range(m + 1))
        for i, a in enumerate(word1, 1):
            cur = [i] + [0] * m
            for j in range(1, m + 1):
                if a == word2[j - 1]:
                    cur[j] = prev[j - 1]
                else:
                    cur[j] = 1 + min(prev[j], cur[j - 1], prev[j - 1])
            prev = cur
        return prev[m]
''',
    ),
    problem(
        slug="burst-balloons",
        title="Burst Balloons",
        difficulty="HARD",
        topics=["dynamic-programming"],
        tags=["dp", "interval-dp"],
        statement="""
A row of balloons carries the numbers `nums[0..n-1]`. You burst all of them one at a time, in any order you choose. Bursting balloon `i` earns `left * nums[i] * right` coins, where `left` and `right` are the numbers on the nearest balloons still intact to its left and right. If there is no balloon on a side, treat that side's number as `1`.

Return the maximum total number of coins you can earn.
""",
        constraints="- `1 <= nums.length <= 200` (LeetCode allows 300; lowered so an O(n^3) Python solution fits comfortably)\n- `0 <= nums[i] <= 100`",
        hints=["Thinking about which balloon is burst first leads to neighbours that change. Think about which balloon in an interval is burst last instead.", "If k is the last burst inside the open interval (l, r), its neighbours at that moment are exactly l and r."],
        editorial="Pad `nums` with `1` on each side. Let `D[l][r]` be the best score for bursting every balloon strictly between `l` and `r`. Choosing `k` as the last one burst there gives `D[l][k] + D[k][r] + v[l] * v[k] * v[r]`. Fill intervals by increasing length; the answer is `D[0][n+1]`. O(n^3) time, O(n^2) space.",
        signature=fn("maxCoins", [("nums", "int[]")], "int"),
        samples=[([[2, 4, 3]], "Burst 4 first (2*4*3 = 24), then 2 (1*2*3 = 6), then 3 (1*3*1 = 3): 33."), ([[6]], "A single balloon earns 1 * 6 * 1 = 6.")],
        hidden=lambda rng: [[[0]], [[100]], [[1, 5]], [[0, 0, 0]], [ints(rng, 10, 0, 100)], [ints(rng, 200, 0, 100)], [[100] * 200], [ints(rng, 200, 0, 3)], [[0] * 200], [ints(rng, 150, 50, 100)]],
        reference='''
class Solution:
    def maxCoins(self, nums: List[int]) -> int:
        v = [1] + nums + [1]
        n = len(v)
        D = [[0] * n for _ in range(n)]
        for length in range(2, n):
            for l in range(0, n - length):
                r = l + length
                vlr = v[l] * v[r]
                Dl = D[l]
                best = 0
                for k in range(l + 1, r):
                    t = Dl[k] + D[k][r] + vlr * v[k]
                    if t > best:
                        best = t
                Dl[r] = best
        return D[0][n - 1]
''',
    ),
    problem(
        slug="regular-expression-matching",
        title="Regular Expression Matching",
        difficulty="HARD",
        topics=["dynamic-programming"],
        tags=["dp", "string", "recursion"],
        statement="""
Implement a tiny pattern matcher. A pattern `p` contains lowercase letters and two special characters:

- `.` matches any single character.
- `*` matches zero or more copies of the element written immediately before it.

Return `true` if `p` matches the **entire** string `s` (not just part of it), otherwise `false`.
""",
        constraints="- `1 <= s.length <= 20`\n- `1 <= p.length <= 20`\n- `s` consists of lowercase English letters.\n- `p` consists of lowercase English letters, `.` and `*`.\n- Every `*` is preceded by a letter or `.`.",
        hints=["Let match(i, j) say whether s[i:] matches p[j:].", "If p[j+1] is '*', either skip the pair (j + 2) or consume one matching character of s and stay at j. Memoize — plain backtracking is exponential on patterns like a*a*a*…"],
        editorial="Define `M[i][j]`: does `s[i:]` match `p[j:]`? Let `first = i < len(s) and p[j] in (s[i], '.')`. If `p[j+1] == '*'`, `M[i][j] = M[i][j+2] or (first and M[i+1][j])`; otherwise `M[i][j] = first and M[i+1][j+1]`. Fill from the end. O(|s| * |p|) time and space.",
        signature=fn("isMatch", [("s", "string"), ("p", "string")], "boolean"),
        samples=[(["abbb", "ab*"], "b* absorbs three b's."), (["cab", ".a"], "The pattern covers only two characters: false."), (["xyz", "x.*"], ".* matches \"yz\".")],
        hidden=_regex_cases,
        reference='''
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        n, m = len(s), len(p)
        M = [[False] * (m + 1) for _ in range(n + 1)]
        M[n][m] = True
        for i in range(n, -1, -1):
            for j in range(m - 1, -1, -1):
                first = i < n and p[j] in (s[i], ".")
                if j + 1 < m and p[j + 1] == "*":
                    M[i][j] = M[i][j + 2] or (first and M[i + 1][j])
                else:
                    M[i][j] = first and M[i + 1][j + 1]
        return M[0][0]
''',
    ),
]
