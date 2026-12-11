"""
CodeForge originals: arrays / hashing and two pointers.
"""
from cf import problem, fn


def _rints(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def _walk(rng, n, start, step, lo=0, hi=10**6):
    out, cur = [], start
    for _ in range(n):
        cur = min(hi, max(lo, cur + rng.randint(-step, step)))
        out.append(cur)
    return out


def _digit_numbers(rng, n, bases, maxzeros=3):
    out = []
    for _ in range(n):
        digs = list(rng.choice(bases))
        rng.shuffle(digs)
        for _ in range(rng.randint(0, maxzeros)):
            if len(digs) < 9:
                digs.insert(rng.randint(0, len(digs)), "0")
        if digs[0] == "0" and len(digs) > 1:
            # leading zeros are not allowed in a plain integer
            k = next(i for i, c in enumerate(digs) if c != "0") if any(c != "0" for c in digs) else 0
            digs[0], digs[k] = digs[k], digs[0]
        out.append(int("".join(digs)))
    return out


def _word_list(rng, n, alphabet, lo, hi):
    return ["".join(rng.choice(alphabet) for _ in range(rng.randint(lo, hi))) for _ in range(n)]


def _rotated_words(rng, n, bases):
    out = []
    for _ in range(n):
        w = rng.choice(bases)
        k = rng.randrange(len(w))
        out.append(w[k:] + w[:k])
    return out


def _vowel_string(rng, n, palin):
    letters = "abcdefghijklmnopqrstuvwxyz"
    vowels = "aeiou"
    if not palin:
        return "".join(rng.choice(letters) for _ in range(n))
    half = [rng.choice(vowels) for _ in range(n // 6)]
    seq = half + ([rng.choice(vowels)] if rng.random() < 0.5 else []) + half[::-1]
    out = []
    for v in seq:
        out.extend(rng.choice("bcdfgh") for _ in range(rng.randint(0, 4)))
        out.append(v)
    return "".join(out)[:n] if len("".join(out)) <= n else "".join(out)


PROBLEMS = [
    problem(
        slug="next-twin-index",
        title="Next Twin Index",
        difficulty="EASY",
        topics=["arrays-hashing"],
        tags=["hash-map", "array"],
        statement="""
A warehouse scanner logs one product code per scan, in order. For every scan `i`, the staff want to know when the same code shows up **again**.

Return an array `ans` of the same length as `codes`, where `ans[i]` is the smallest index `j > i` with `codes[j] == codes[i]`, or `-1` if that code is never scanned again after position `i`.
""",
        constraints="- `1 <= codes.length <= 10^5`\n- `-10^9 <= codes[i] <= 10^9`",
        hints=["Scanning from the right, what do you need to remember about each code?", "Keep a map from a code to the most recent (leftmost so far) index where you saw it."],
        editorial="Walk the array from right to left with a hash map `last` from code to the nearest index to its right. Before overwriting `last[code]` with `i`, the old value is exactly the answer for `i` (or `-1` if absent). O(n) time and space.",
        signature=fn("nextTwin", [("codes", "int[]")], "int[]"),
        samples=[
            ([[5, 3, 5, 3, 5, 9]], "Index 0 (5) repeats at 2, index 1 (3) at 3, index 2 (5) at 4; the rest never repeat."),
            ([[7, 7]], "Only the first 7 has a later twin."),
        ],
        hidden=lambda rng: [
            [[42]],
            [[1, 2, 3, 4, 5]],
            [[-8, -8, -8, -8]],
            [_rints(rng, 30, -3, 3)],
            [[10**9, -10**9, 10**9, -10**9, 0, 0]],
            [_rints(rng, 5000, -50, 50)],
            [_rints(rng, 100000, -10**9, 10**9)],
            [_rints(rng, 100000, 0, 20)],
        ],
        reference='''
class Solution:
    def nextTwin(self, codes: List[int]) -> List[int]:
        n = len(codes)
        ans = [-1] * n
        last = {}
        for i in range(n - 1, -1, -1):
            ans[i] = last.get(codes[i], -1)
            last[codes[i]] = i
        return ans
''',
    ),
    problem(
        slug="bookend-subarrays",
        title="Bookend Subarrays",
        difficulty="EASY",
        topics=["arrays-hashing"],
        tags=["hash-map", "counting"],
        statement="""
A subarray is called a **bookend** if its first and last elements are equal. A subarray of length 1 trivially qualifies.

Given an integer array `nums`, return how many of its (non-empty, contiguous) subarrays are bookends. Subarrays at different positions count separately even if their contents match.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `-10^9 <= nums[i] <= 10^9`\n- The answer can exceed 32 bits.",
        hints=["Fix the right end of the subarray. Which left ends work?", "If the value at the right end has appeared `c` times before, it can pair with `c` earlier left ends plus itself."],
        editorial="Sweep left to right with a counter `seen`. When the current value has been seen `c` times before, it closes `c + 1` bookend subarrays (itself plus one per earlier equal element). Add `c + 1` to the answer and increment the counter. O(n).",
        signature=fn("countBookends", [("nums", "int[]")], "long"),
        samples=[
            ([[4, 1, 4]], "[4], [1], [4], and [4,1,4] are bookends: 4."),
            ([[2, 2, 2]], "Three singles, two [2,2] and one [2,2,2]: 6."),
        ],
        hidden=lambda rng: [
            [[9]],
            [[1, 2]],
            [[-1, -1]],
            [_rints(rng, 40, -2, 2)],
            [[3, 4, 3, 4, 3, 4]],
            [_rints(rng, 2000, -10**9, 10**9)],
            [[7] * 100000],
            [_rints(rng, 100000, -30, 30)],
        ],
        reference='''
class Solution:
    def countBookends(self, nums: List[int]) -> int:
        seen = {}
        total = 0
        for x in nums:
            c = seen.get(x, 0) + 1
            total += c
            seen[x] = c
        return total
''',
    ),
    problem(
        slug="running-favorite",
        title="Running Favorite",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["hash-map", "prefix"],
        statement="""
A radio station tallies song requests as they come in. After each request, the station announces its current **favorite**: the song id requested most often so far. When several songs share the highest count, the **smallest id** is the favorite.

Given the stream `requests`, return an array `ans` where `ans[i]` is the favorite after the first `i + 1` requests have been processed.
""",
        constraints="- `1 <= requests.length <= 10^5`\n- `1 <= requests[i] <= 10^9`",
        hints=["Recomputing the maximum after every request is too slow.", "After one request, only one song's count changes. Compare that song with the current favorite only."],
        editorial="Keep a count map and the current best pair (count, id). A request only increases one count, so the new favorite is either the old favorite or the song just requested: switch if its count is larger, or equal with a smaller id. O(n).",
        signature=fn("favorites", [("requests", "int[]")], "int[]"),
        samples=[
            ([[5, 3, 3, 5, 5]], "After 5: 5. After 3: tie at 1, smallest id is 3. After 3: 3 leads. After 5: tie at 2, smallest is 3. After 5: 5 leads."),
            ([[8]], "One request, one favorite."),
        ],
        hidden=lambda rng: [
            [[1]],
            [[9, 8, 7, 6, 5]],
            [[4, 4, 4, 4]],
            [_rints(rng, 30, 1, 5)],
            [[10**9, 1, 10**9, 1, 1, 10**9, 10**9]],
            [_rints(rng, 3000, 1, 100)],
            [_rints(rng, 100000, 1, 1000)],
            [_rints(rng, 100000, 1, 10**9)],
        ],
        reference='''
class Solution:
    def favorites(self, requests: List[int]) -> List[int]:
        cnt = {}
        bc, bv = 0, 0
        ans = []
        for v in requests:
            c = cnt.get(v, 0) + 1
            cnt[v] = c
            if c > bc or (c == bc and v < bv):
                bc, bv = c, v
            ans.append(bv)
        return ans
''',
    ),
    problem(
        slug="echo-pairs",
        title="Echo Pairs",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["hash-map", "counting"],
        statement="""
Two positions `i < j` of an integer array `nums` form an **echo pair** when the sum of their values equals the distance between them:

`nums[i] + nums[j] == j - i`

Return the number of echo pairs in `nums`.
""",
        constraints="- `2 <= nums.length <= 10^5`\n- `-10^5 <= nums[i] <= 10^5`\n- The answer can exceed 32 bits.",
        hints=["Move everything that depends only on `i` to one side of the equation, and everything that depends only on `j` to the other.", "Rewrite as `nums[i] + i == j - nums[j]`. Count, for each `j`, how many earlier `i` produce that exact value."],
        editorial="The condition rearranges to `nums[i] + i == j - nums[j]`. Sweep `j` from left to right; before inserting index `j`, look up `j - nums[j]` in a counter of `nums[i] + i` over earlier indices, add the count, then insert `nums[j] + j`. O(n).",
        signature=fn("countEchoPairs", [("nums", "int[]")], "long"),
        samples=[
            ([[1, 0, 3, -1]], "Only (0,1) works: 1 + 0 = 1 = 1 - 0. Every other pair has a sum different from its distance."),
            ([[0, 0, 0]], "No pair sums to a positive distance."),
        ],
        hidden=lambda rng: [
            [[0, 1]],
            [[5, 5]],
            [[-3, 4, -2, 5, 1, 0]],
            [_rints(rng, 40, -6, 6)],
            [[(50 - i) if i % 2 == 0 else (i - 50) for i in range(100)]],
            [_rints(rng, 3000, -10**5, 10**5)],
            [[(50000 - i) if i % 2 == 0 else (i - 50000) for i in range(100000)]],
            [_rints(rng, 100000, -10**5, 10**5)],
        ],
        reference='''
class Solution:
    def countEchoPairs(self, nums: List[int]) -> int:
        seen = {}
        total = 0
        for j, v in enumerate(nums):
            total += seen.get(j - v, 0)
            k = v + j
            seen[k] = seen.get(k, 0) + 1
        return total
''',
    ),
    problem(
        slug="rotation-families",
        title="Rotation Families",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["hash-map", "string"],
        statement="""
Two strings are **cousins** if one can be turned into the other by repeatedly moving the first character to the end (a cyclic rotation, possibly by zero steps). Cousin-ness is transitive, so the strings in `words` split into **families** of mutual cousins. Identical strings are cousins of each other, and every occurrence in `words` counts as a separate member.

Return the number of families that contain **at least two** members.
""",
        constraints="- `1 <= words.length <= 2 * 10^4`\n- `1 <= words[i].length <= 30`\n- `words[i]` consists of lowercase English letters.",
        hints=["Comparing every pair of words is far too slow.", "Give every family a single canonical representative, for example the smallest rotation, and group by it."],
        editorial="Canonical form: for each word, take the lexicographically smallest of its rotations (`min(w[i:] + w[:i])`). Two words are cousins exactly when their canonical forms match. Count canonical forms occurring at least twice. O(n * L^2) with L <= 30.",
        signature=fn("countRotationFamilies", [("words", "string[]")], "int"),
        samples=[
            ([["abc", "bca", "cab", "acb", "xyz"]], "abc, bca and cab are one family of three; acb and xyz are alone: 1."),
            ([["aa", "aa", "ab", "ba", "c"]], "aa,aa share a family; ab,ba share a family; c is alone: 2."),
        ],
        hidden=lambda rng: [
            [["a"]],
            [["a", "a"]],
            [["ab", "ba", "abc", "cab", "x"]],
            [_word_list(rng, 40, "ab", 1, 5)],
            [["aaaa", "aaa", "aaaaa", "aaaa"]],
            [_word_list(rng, 3000, "abc", 4, 8)],
            [_word_list(rng, 20000, "ab", 12, 12)],
            [_rotated_words(rng, 20000, _word_list(rng, 3000, "abcdefghijklmnopqrstuvwxyz", 30, 30))],
        ],
        reference='''
class Solution:
    def countRotationFamilies(self, words: List[str]) -> int:
        cnt = {}
        for w in words:
            d = w + w
            n = len(w)
            key = min(d[i:i + n] for i in range(n))
            cnt[key] = cnt.get(key, 0) + 1
        return sum(1 for c in cnt.values() if c >= 2)
''',
    ),
    problem(
        slug="digit-twin-pairs",
        title="Digit Twin Pairs",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["hash-map", "counting", "math"],
        statement="""
Two non-negative integers are **digit twins** if they contain exactly the same multiset of non-zero decimal digits. Zeros are ignored completely, so `105` and `51` are twins, and so are `0` and `0`, or `0` and `1000` (neither has any non-zero digit).

Given `nums`, return the number of index pairs `i < j` such that `nums[i]` and `nums[j]` are digit twins.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `0 <= nums[i] <= 10^9`\n- The answer can exceed 32 bits.",
        hints=["Find a canonical key that two numbers share exactly when they are twins.", "Sort the non-zero digits of each number to get that key, then count equal keys."],
        editorial="Key = the sorted string of a number's non-zero digits. Walk the array keeping a count per key; each element adds the current count of its key to the answer before incrementing it. O(n * d log d) with d <= 10 digits.",
        signature=fn("countTwinPairs", [("nums", "int[]")], "long"),
        samples=[
            ([[105, 51, 15, 7]], "105, 51 and 15 all use digits {1,5}: three pairs."),
            ([[0, 100, 20, 200]], "0 and 100 are twins (no non-zero digits); 20 and 200 are twins: 2 pairs."),
        ],
        hidden=lambda rng: [
            [[0]],
            [[0, 0]],
            [[10**9, 1, 10, 100]],
            [_rints(rng, 40, 0, 120)],
            [[123, 321, 1203, 3021, 2310, 99, 909, 9009, 1, 5]],
            [_digit_numbers(rng, 3000, ["123", "1123", "9", "55"], 3)],
            [_digit_numbers(rng, 100000, ["123", "1123", "9", "55", "4562"], 3)],
            [_rints(rng, 100000, 0, 10**9)],
        ],
        reference='''
class Solution:
    def countTwinPairs(self, nums: List[int]) -> int:
        seen = {}
        total = 0
        for x in nums:
            key = "".join(sorted(c for c in str(x) if c != "0"))
            c = seen.get(key, 0)
            total += c
            seen[key] = c + 1
        return total
''',
    ),
    problem(
        slug="even-census-subarrays",
        title="Even Census Subarrays",
        difficulty="HARD",
        topics=["arrays-hashing"],
        tags=["prefix-parity", "hashing"],
        statement="""
A subarray is a **perfect census** if every distinct value inside it occurs an **even** number of times (a value that does not appear at all is fine).

Given an integer array `nums`, return the number of non-empty perfect-census subarrays. Different positions count separately.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `1 <= nums[i] <= 10^9`\n- The answer can exceed 32 bits.",
        hints=["Think about the parity of each value's count in a prefix.", "A subarray is a perfect census exactly when the prefix before it and the prefix ending at it have the same parity pattern for every value.", "Values go up to 10^9 and there can be many distinct ones, so you cannot store a bitmask per prefix. Give each value a fixed pseudo-random 64-bit number and track the XOR of numbers of values with odd count."],
        editorial="Let `P[i]` be the set of values with odd count in the first `i` elements. A subarray `(l, r]` is perfect iff `P[l] == P[r]`. Represent the set as an XOR of fixed pseudo-random 64-bit tags (flipping a value's tag toggles its parity), then count equal prefix signatures with a hash map: for each prefix, add how many earlier prefixes have the same signature. A strong mixing function (splitmix64) makes accidental collisions negligible. O(n).",
        signature=fn("countEvenCensus", [("nums", "int[]")], "long"),
        samples=[
            ([[2, 5, 5, 2]], "[5,5] and [2,5,5,2] qualify: 2."),
            ([[1, 1, 1, 1]], "[1,1] three times plus [1,1,1,1]: 4."),
        ],
        hidden=lambda rng: [
            [[1]],
            [[3, 3]],
            [[1, 2, 3, 4, 5]],
            [_rints(rng, 30, 1, 3)],
            [[1, 2, 1, 2, 3, 3, 2, 1, 2, 1]],
            [_rints(rng, 4000, 1, 6)],
            [_rints(rng, 100000, 1, 2)],
            [_rints(rng, 100000, 1, 10)],
            [_rints(rng, 100000, 1, 10**9)],
        ],
        reference='''
class Solution:
    def countEvenCensus(self, nums: List[int]) -> int:
        M = (1 << 64) - 1
        def tag(x):
            z = (x * 0x9E3779B97F4A7C15 + 0xD1B54A32D192ED03) & M
            z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M
            z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M
            return z ^ (z >> 31)
        tags = {}
        sig = 0
        seen = {0: 1}
        total = 0
        for x in nums:
            t = tags.get(x)
            if t is None:
                t = tags[x] = tag(x)
            sig ^= t
            c = seen.get(sig, 0)
            total += c
            seen[sig] = c + 1
        return total
''',
    ),
    problem(
        slug="widest-price-band",
        title="Widest Price Band",
        difficulty="EASY",
        topics=["two-pointers"],
        tags=["two-pointers", "sorted"],
        statement="""
A shop lists its item prices in non-decreasing order. A customer picks a **price band**: a closed interval `[x, x + width]`. Every item whose price falls inside the band is considered "in range".

Return the largest number of items that can be in range for a single band, choosing `x` freely.
""",
        constraints="- `1 <= prices.length <= 10^5`\n- `0 <= prices[i] <= 10^9`, sorted in non-decreasing order\n- `0 <= width <= 10^9`",
        hints=["An optimal band can start exactly at some item's price.", "Because the prices are sorted, the items in a band form a contiguous block. Slide a window and shrink it from the left while it is too wide."],
        editorial="Two pointers over the sorted array: advance `r`, and while `prices[r] - prices[l] > width` advance `l`. The answer is the largest `r - l + 1` seen. O(n).",
        signature=fn("widestBand", [("prices", "int[]"), ("width", "int")], "int"),
        samples=[
            ([[1, 2, 4, 8, 9, 10], 2], "Band [8,10] holds 8, 9, 10: 3 items."),
            ([[5, 5, 5], 0], "All three equal prices fit in a zero-width band."),
        ],
        hidden=lambda rng: [
            [[0], 0],
            [[1, 3, 5, 7], 0],
            [[1, 3, 5, 7], 1000],
            [sorted(_rints(rng, 30, 0, 50)), 5],
            [[0, 10**9], 10**9],
            [sorted(_rints(rng, 5000, 0, 10**9)), 10**7],
            [sorted(_rints(rng, 100000, 0, 10**9)), 5 * 10**6],
            [sorted(_rints(rng, 100000, 0, 10**9)), 5 * 10**8],
        ],
        reference='''
class Solution:
    def widestBand(self, prices: List[int], width: int) -> int:
        best = 0
        l = 0
        for r in range(len(prices)):
            while prices[r] - prices[l] > width:
                l += 1
            best = max(best, r - l + 1)
        return best
''',
    ),
    problem(
        slug="vowel-mirror",
        title="Vowel Mirror",
        difficulty="EASY",
        topics=["two-pointers"],
        tags=["two-pointers", "string"],
        statement="""
Look only at the vowels (`a`, `e`, `i`, `o`, `u`) of a lowercase string `s`, in the order they appear, and ignore all consonants.

Return `true` if that vowel sequence reads the same forwards and backwards (a string with no vowels or a single vowel counts as mirrored), otherwise return `false`.
""",
        constraints="- `1 <= s.length <= 10^5`\n- `s` consists of lowercase English letters.",
        hints=["You do not need to build a new string.", "Move one pointer in from each end, skipping consonants, and compare the vowels you land on."],
        editorial="Place `l` at the start and `r` at the end. Advance `l` past consonants and retreat `r` past consonants; if both are still in range and the vowels differ, return false. Otherwise move both inward. O(n) time, O(1) extra space.",
        signature=fn("isVowelMirror", [("s", "string")], "boolean"),
        samples=[
            (["abecode"], "Vowels are a, e, o, e; the two ends differ, so false."),
            (["tomato"], "Vowels o, a, o read the same both ways: true."),
        ],
        hidden=lambda rng: [
            ["x"],
            ["a"],
            ["bcdfg"],
            ["aeiou"],
            ["abcdeedcba"],
            [_vowel_string(rng, 200, False)],
            [_vowel_string(rng, 100000, True)],
            ["u" + "b" * 99998 + "a"],
            ["ab" * 49999 + "a"],
        ],
        reference='''
class Solution:
    def isVowelMirror(self, s: str) -> bool:
        vow = set("aeiou")
        l, r = 0, len(s) - 1
        while l < r:
            while l < r and s[l] not in vow:
                l += 1
            while l < r and s[r] not in vow:
                r -= 1
            if l < r:
                if s[l] != s[r]:
                    return False
                l += 1
                r -= 1
        return True
''',
    ),
    problem(
        slug="tolerant-handshakes",
        title="Tolerant Handshakes",
        difficulty="MEDIUM",
        topics=["two-pointers"],
        tags=["two-pointers", "sorted", "counting"],
        statement="""
Two delegations arrive at a summit. The heights of the first group are in `a` and those of the second group are in `b`, both sorted in non-decreasing order. A member of one group can shake hands with a member of the other only if their heights differ by at most `d`.

Count the pairs `(i, j)` (one member from each group) whose heights differ by at most `d`. Members with equal heights are still different people, so each pair of indices counts.
""",
        constraints="- `1 <= a.length, b.length <= 5 * 10^4`\n- `0 <= a[i], b[j] <= 10^9`, each array sorted in non-decreasing order\n- `0 <= d <= 10^9`\n- The answer can exceed 32 bits.",
        hints=["For one fixed `a[i]`, the compatible `b[j]` form a contiguous block.", "As `a[i]` grows, both ends of that block only move right. Use two moving pointers instead of restarting."],
        editorial="For each `a[i]`, maintain `lo` = first index with `b[lo] >= a[i] - d` and `hi` = first index with `b[hi] > a[i] + d`. Both are monotone in `i`, so each pointer sweeps `b` once; add `hi - lo` for every `i`. O(n + m).",
        signature=fn("countHandshakes", [("a", "int[]"), ("b", "int[]"), ("d", "int")], "long"),
        samples=[
            ([[1, 4, 6], [2, 5, 9], 1], "Pairs: (1,2), (4,5), (6,5): 3."),
            ([[3, 3], [3, 3, 3], 0], "All 2 * 3 pairs match."),
        ],
        hidden=lambda rng: [
            [[0], [0], 0],
            [[1], [10], 5],
            [[1, 2, 3], [100, 200], 10],
            [sorted(_rints(rng, 20, 0, 30)), sorted(_rints(rng, 25, 0, 30)), 3],
            [[5] * 10, [5] * 10, 0],
            [sorted(_rints(rng, 2000, 0, 10**9)), sorted(_rints(rng, 3000, 0, 10**9)), 10**6],
            [sorted(_rints(rng, 50000, 0, 10**6)), sorted(_rints(rng, 50000, 0, 10**6)), 500],
            [sorted(_rints(rng, 50000, 0, 10**9)), sorted(_rints(rng, 50000, 0, 10**9)), 10**9],
        ],
        reference='''
class Solution:
    def countHandshakes(self, a: List[int], b: List[int], d: int) -> int:
        m = len(b)
        lo = hi = 0
        total = 0
        for x in a:
            while lo < m and b[lo] < x - d:
                lo += 1
            while hi < m and b[hi] <= x + d:
                hi += 1
            total += hi - lo
        return total
''',
    ),
    problem(
        slug="band-sum-subarrays",
        title="Band Sum Subarrays",
        difficulty="MEDIUM",
        topics=["two-pointers"],
        tags=["two-pointers", "sliding-window", "counting"],
        statement="""
A cafe records the number of orders in each of `n` consecutive hours (all positive). A stretch of consecutive hours is called **comfortable** if the total orders in it are at least `lo` and at most `hi`.

Return the number of comfortable stretches (non-empty contiguous subarrays) of `orders`.
""",
        constraints="- `1 <= orders.length <= 10^5`\n- `1 <= orders[i] <= 10^4`\n- `1 <= lo <= hi <= 10^9`\n- The answer can exceed 32 bits.",
        hints=["With only positive numbers, a window's sum grows when it is extended.", "Counting stretches with sum at most `X` is easy with two pointers. How can you combine two such counts?"],
        editorial="Let `f(X)` be the number of subarrays with sum at most `X`; positivity makes it a standard sliding window: for each right end, advance the left end until the sum is at most `X`, and add the window length. The answer is `f(hi) - f(lo - 1)`. O(n).",
        signature=fn("countComfortable", [("orders", "int[]"), ("lo", "int"), ("hi", "int")], "long"),
        samples=[
            ([[2, 1, 3, 2], 3, 5], "Comfortable stretches: [3], [2,1], [1,3] and [3,2]."),
            ([[5], 5, 5], "The single hour sums to exactly 5."),
        ],
        hidden=lambda rng: [
            [[1], 1, 1],
            [[1], 2, 3],
            [[4, 4, 4], 4, 8],
            [_rints(rng, 30, 1, 6), 7, 15],
            [[10000] * 50, 1, 10**9],
            [_rints(rng, 3000, 1, 100), 500, 900],
            [_rints(rng, 100000, 1, 100), 2000, 3000],
            [_rints(rng, 100000, 1, 10000), 10**6, 5 * 10**6],
        ],
        reference='''
class Solution:
    def countComfortable(self, orders: List[int], lo: int, hi: int) -> int:
        def at_most(x):
            if x <= 0:
                return 0
            l = 0
            s = 0
            res = 0
            for r, v in enumerate(orders):
                s += v
                while s > x:
                    s -= orders[l]
                    l += 1
                res += r - l + 1
            return res
        return at_most(hi) - at_most(lo - 1)
''',
    ),
    problem(
        slug="calm-subarray-census",
        title="Calm Subarray Census",
        difficulty="HARD",
        topics=["two-pointers", "arrays-hashing"],
        tags=["monotonic-deque", "two-pointers", "counting"],
        statement="""
A sensor reports one temperature reading per minute. A stretch of consecutive readings is **calm** if the difference between its highest and lowest reading is at most `d`.

Return the number of calm stretches (non-empty contiguous subarrays) in `readings`.
""",
        constraints="- `1 <= readings.length <= 10^5`\n- `0 <= readings[i] <= 10^9`\n- `0 <= d <= 10^9`\n- The answer can exceed 32 bits.",
        hints=["If a stretch is calm, every stretch inside it is calm too.", "For each right end, there is a leftmost start that works, and that start never moves left as the right end grows.", "You need the window's maximum and minimum while both ends move; monotonic deques give them in amortised O(1)."],
        editorial="Two pointers with two monotonic deques (one decreasing for the max, one increasing for the min). For each right end `r`, push `r`, then while `max - min > d` advance `l` (popping deque fronts that fall out of range). Every start in `[l, r]` gives a calm stretch, so add `r - l + 1`. O(n).",
        signature=fn("countCalm", [("readings", "int[]"), ("d", "int")], "long"),
        samples=[
            ([[3, 5, 4, 9], 2], "Calm: four singles, [3,5], [5,4], [3,5,4]: 7."),
            ([[7, 7, 7], 0], "All 6 subarrays have spread 0."),
        ],
        hidden=lambda rng: [
            [[1], 0],
            [[1, 100], 5],
            [[1, 100], 99],
            [_rints(rng, 40, 0, 20), 4],
            [[5, 1, 5, 1, 5, 1], 3],
            [_walk(rng, 3000, 500, 3, 0, 1000), 10],
            [_walk(rng, 100000, 500000, 5, 0, 10**6), 40],
            [_rints(rng, 100000, 0, 10**9), 5 * 10**8],
        ],
        reference='''
class Solution:
    def countCalm(self, readings: List[int], d: int) -> int:
        mx, mn = deque(), deque()
        l = 0
        total = 0
        for r, v in enumerate(readings):
            while mx and readings[mx[-1]] <= v:
                mx.pop()
            mx.append(r)
            while mn and readings[mn[-1]] >= v:
                mn.pop()
            mn.append(r)
            while readings[mx[0]] - readings[mn[0]] > d:
                l += 1
                if mx[0] < l:
                    mx.popleft()
                if mn[0] < l:
                    mn.popleft()
            total += r - l + 1
        return total
''',
    ),
    problem(
        slug="product-ceiling-pairs",
        title="Product Ceiling Pairs",
        difficulty="HARD",
        topics=["two-pointers"],
        tags=["two-pointers", "sorting", "counting", "case-analysis"],
        statement="""
Given an integer array `nums` (it may contain negative numbers and zeros) and an integer `limit`, count the index pairs `i < j` whose product does not exceed the limit:

`nums[i] * nums[j] <= limit`

`limit` can be negative, zero or positive.
""",
        constraints="- `2 <= nums.length <= 10^5`\n- `-10^4 <= nums[i] <= 10^4`\n- `-10^8 <= limit <= 10^8`\n- The answer can exceed 32 bits.",
        hints=["Pair order does not matter, so you may sort the array or split it by sign.", "Products of two negatives and of two positives are positive; mixed-sign pairs are negative; any pair containing a zero gives 0. Handle the sign classes separately.", "Within one sign class, use two pointers on the sorted absolute values: if the product of the smallest and largest still fits, the smallest fits with everything in between."],
        editorial="Split values into negatives (store absolute values), zeros and positives, sort both sign lists. If `limit >= 0`: all pairs with a zero count, all mixed-sign pairs count (product < 0), and for same-sign groups count pairs with `x * y <= limit` by two pointers (`l` at start, `r` at end: if `A[l] * A[r] <= limit` then `A[l]` works with all of `l+1..r`, add `r - l` and move `l`, else move `r`). If `limit < 0`: only mixed-sign pairs can qualify, and they need `|x| * y >= -limit`; for each negative, binary search or sweep two pointers for the smallest positive that is large enough. O(n log n).",
        signature=fn("countProductPairs", [("nums", "int[]"), ("limit", "int")], "long"),
        samples=[
            ([[2, -3, 0, 4], 0], "Pairs with product <= 0: (2,-3)=-6, (2,0), (-3,0), (-3,4)=-12, (0,4): 5. Only (2,4)=8 fails."),
            ([[-2, -2, 3], -5], "Only (-2,3) = -6 qualifies, twice: 2."),
        ],
        hidden=lambda rng: [
            [[0, 0], 0],
            [[1, 1], 0],
            [[-1, -1], 1],
            [_rints(rng, 30, -5, 5), 6],
            [_rints(rng, 30, -5, 5), -6],
            [_rints(rng, 30, -5, 5), 0],
            [_rints(rng, 2000, -10**4, 10**4), 5 * 10**6],
            [_rints(rng, 100000, -10**4, 10**4), 10**7],
            [_rints(rng, 100000, -10**4, 10**4), -10**7],
            [_rints(rng, 100000, -10**4, 10**4), 0],
        ],
        reference='''
class Solution:
    def countProductPairs(self, nums: List[int], limit: int) -> int:
        neg = sorted(-x for x in nums if x < 0)
        pos = sorted(x for x in nums if x > 0)
        zeros = sum(1 for x in nums if x == 0)
        n = len(nums)

        def same_sign(arr):
            l, r = 0, len(arr) - 1
            cnt = 0
            while l < r:
                if arr[l] * arr[r] <= limit:
                    cnt += r - l
                    l += 1
                else:
                    r -= 1
            return cnt

        total = 0
        if limit >= 0:
            total += zeros * (zeros - 1) // 2 + zeros * (n - zeros)
            total += len(neg) * len(pos)
            total += same_sign(neg) + same_sign(pos)
        else:
            need = -limit
            j = len(pos)
            for a in neg:
                # smallest positive p with a * p >= need; the threshold shrinks as a grows
                t = (need + a - 1) // a
                while j > 0 and pos[j - 1] >= t:
                    j -= 1
                total += len(pos) - j
        return total
''',
    ),
]
