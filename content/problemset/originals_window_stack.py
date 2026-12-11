"""
CodeForge originals: sliding-window and stack problems.
"""
from cf import problem, fn, cls


# ---------------------------------------------------------------------------
# generators
# ---------------------------------------------------------------------------
def _rl(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def _parity_walk(rng, n):
    """Mostly alternating parities with random adjacent swaps: many balanced windows."""
    vals = [2 * rng.randint(-10**8, 10**8) + (i % 2) for i in range(n)]
    for _ in range(n // 20):
        i = rng.randrange(n - 1)
        vals[i], vals[i + 1] = vals[i + 1], vals[i]
    return vals


def _walk(rng, n, step):
    cur, out = 0, []
    for _ in range(n):
        cur += rng.randint(-step, step)
        out.append(cur)
    return out


def _bracket_string(rng, n, p_open=0.5):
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
    return "".join(out)


def _folded(rng, depth):
    """Random folded message; returns (string, decoded_length)."""
    n_items = rng.randint(1, 4)
    parts, total = [], 0
    for _ in range(n_items):
        if depth > 0 and rng.random() < 0.6:
            body, blen = _folded(rng, depth - 1)
            m = rng.randint(2, 9)
            parts.append("%d[%s]" % (m, body))
            total += m * blen
        else:
            w = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(1, 3)))
            parts.append(w)
            total += len(w)
    return "".join(parts), total


def _folded_case(rng, depth, lo_len=1, max_len=10**12):
    while True:
        s, length = _folded(rng, depth)
        if lo_len <= length <= max_len:
            k = rng.randint(1, min(length, 10**9))
            return [s, k]


def _folded_wide(rng, groups):
    parts, total = [], 0
    for _ in range(groups):
        body, blen = _folded(rng, 3)
        m = rng.randint(2, 9)
        parts.append("%d[%s]" % (m, body))
        total += m * blen
    s = "".join(parts)
    return [s, rng.randint(1, min(total, 10**9))]


def _calls_bounded(rng, depth):
    while True:
        e = _calls(rng, depth, 0)
        if len(e) <= 100000:
            return e


def _calls(rng, depth, budget):
    """Random nested call expression as a string."""
    if depth == 0 or rng.random() < 0.25:
        return str(rng.randint(-1000, 1000))
    name = rng.choice(["sum", "max", "min", "neg"])
    if name == "neg":
        return "neg(%s)" % _calls(rng, depth - 1, budget)
    k = rng.randint(2, 4)
    return "%s(%s)" % (name, ",".join(_calls(rng, depth - 1, budget) for _ in range(k)))


def _calls_chain(rng, depth):
    names = ["sum", "max", "min"]
    pre, post = [], []
    for _ in range(depth):
        nm = rng.choice(names + ["neg"])
        if nm == "neg":
            pre.append("neg(")
            post.append(")")
        else:
            pre.append("%s(%d," % (nm, rng.randint(-1000, 1000)))
            post.append(")")
    return "".join(pre) + str(rng.randint(-1000, 1000)) + "".join(reversed(post))


def _tape_ops(rng, n, p_append=0.6, p_query=0.2, p_open=0.5, pattern=None):
    ops, args, size = ["BalanceTape"], [[]], 0
    pi = 0
    for _ in range(n):
        r = rng.random()
        if r < p_append or size == 0 and r >= p_append + p_query:
            ops.append("append")
            if pattern:
                args.append([pattern[pi % len(pattern)]])
                pi += 1
            else:
                args.append(["(" if rng.random() < p_open else ")"])
            size += 1
        elif r < p_append + p_query:
            ops.append("longestBalanced")
            args.append([])
        else:
            ops.append("erase")
            args.append([])
            size -= 1
    return [ops, args]


PROBLEMS = [
    # ------------------------------------------------------------------ sliding window
    problem(
        slug="quietest-window-start",
        title="Quietest Window Start",
        difficulty="EASY",
        topics=["sliding-window"],
        tags=["fixed-window", "prefix-sum"],
        statement="""
A night-time noise sensor reports one reading per minute in `noise`. A resident wants to schedule a `k`-minute study session during the quietest stretch of the night, where the *loudness* of a stretch is the sum of its `k` consecutive readings.

Return the starting index of the stretch with the smallest loudness. If several stretches share the smallest loudness, return the **earliest** starting index.
""",
        constraints="- `1 <= k <= noise.length <= 10^5`\n- `0 <= noise[i] <= 10^4`",
        hints=["Compute the loudness of the first window, then slide: add the entering reading and subtract the leaving one.", "Only replace the best answer when the new window is strictly smaller, so ties keep the earliest index."],
        editorial="Keep a running sum of the current window of length k. Each step moves the window one minute to the right in O(1). Track the smallest sum and the index where it first occurred. O(n) time, O(1) space.",
        signature=fn("quietestWindowStart", [("noise", "int[]"), ("k", "int")], "int"),
        samples=[
            ([[5, 2, 6, 1, 1, 4], 2], "The window sums are 7, 8, 7, 2, 5; the smallest (2) starts at index 3."),
            ([[3, 1, 1, 3, 1, 1], 2], "Sums are 4, 2, 2, 4, 2. Three windows tie at 2, so the earliest start, 1, is returned."),
        ],
        hidden=lambda rng: [
            [[7], 1],
            [[0, 0, 0, 0], 2],
            [[9, 8, 7, 6, 5], 5],
            [_rl(rng, 40, 0, 20), 7],
            [_rl(rng, 1000, 0, 10000), 100],
            [_rl(rng, 100000, 0, 10000), 50000],
            [_rl(rng, 100000, 0, 10000), 1],
            [_rl(rng, 100000, 0, 3), 777],
            [[10000] * 100000, 99999],
        ],
        reference='''
class Solution:
    def quietestWindowStart(self, noise: List[int], k: int) -> int:
        cur = sum(noise[:k])
        best, idx = cur, 0
        for i in range(k, len(noise)):
            cur += noise[i] - noise[i - k]
            if cur < best:
                best, idx = cur, i - k + 1
        return idx
''',
    ),
    problem(
        slug="even-odd-balanced-windows",
        title="Even-Odd Balanced Windows",
        difficulty="EASY",
        topics=["sliding-window"],
        tags=["fixed-window", "counting"],
        statement="""
A window is a block of `k` consecutive elements of `nums`. Call a window **balanced** if it contains exactly as many even numbers as odd numbers.

Return how many windows of `nums` are balanced. (Zero and negative even numbers count as even.)
""",
        constraints="- `1 <= k <= nums.length <= 10^5`\n- `-10^9 <= nums[i] <= 10^9`",
        hints=["If `k` is odd, no window can be balanced.", "Maintain the number of odd values in the current window while sliding; the window is balanced when that count is `k / 2`."],
        editorial="Track the odd count in the current window and update it by looking only at the element entering and the element leaving. A window is balanced exactly when `k` is even and the odd count equals `k / 2`. O(n).",
        signature=fn("countBalancedWindows", [("nums", "int[]"), ("k", "int")], "int"),
        samples=[
            ([[1, 2, 3, 5, 4, 6], 4], "[2,3,5,4] and [3,5,4,6] each hold two even and two odd values; [1,2,3,5] has three odd values."),
            ([[2, 4, 6], 3], "k is odd, so no window can be balanced."),
        ],
        hidden=lambda rng: [
            [[5], 1],
            [[2, 3], 2],
            [[-4, -3, 0, 7, 8, -1], 2],
            [[2, 4, 6, 8, 10, 12], 4],
            [_rl(rng, 60, -50, 50), 6],
            [_rl(rng, 1000, -10**9, 10**9), 10],
            [_parity_walk(rng, 100000), 40000],
            [_parity_walk(rng, 100000), 2],
            [_parity_walk(rng, 100000), 99998],
            [_rl(rng, 100000, -10**9, 10**9), 50001],
        ],
        reference='''
class Solution:
    def countBalancedWindows(self, nums: List[int], k: int) -> int:
        if k % 2:
            return 0
        odd = sum(x % 2 for x in nums[:k])
        res = 1 if odd * 2 == k else 0
        for i in range(k, len(nums)):
            odd += nums[i] % 2 - nums[i - k] % 2
            if odd * 2 == k:
                res += 1
        return res
''',
    ),
    problem(
        slug="calm-segment-count",
        title="Calm Segment Count",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["variable-window", "counting", "hash-map"],
        statement="""
A radio station logs the song id played in each time slot, in `songs`. A contiguous run of slots is called **calm** if it uses at most `k` different song ids.

Return the number of calm runs (contiguous, non-empty subarrays). Runs at different positions count separately even if they look identical.
""",
        constraints="- `1 <= songs.length <= 10^5`\n- `1 <= songs[i] <= 10^9`\n- `1 <= k <= songs.length`\n- The answer can exceed 32 bits.",
        hints=["If a run is calm, every run inside it is calm too.", "For each right end `r`, find the smallest left end `l` such that `songs[l..r]` is still calm; then exactly `r - l + 1` calm runs end at `r`.", "Keep a frequency map for the window and move `l` forward while it holds more than `k` keys."],
        editorial="For a fixed right end, the valid left ends form a contiguous range because calmness is preserved when shrinking a run. Maintain a window `[l, r]` with a frequency map; after adding `songs[r]`, advance `l` while there are more than `k` distinct ids. Then `r - l + 1` runs end at `r`. Summing gives the answer in O(n).",
        signature=fn("countCalmSegments", [("songs", "int[]"), ("k", "int")], "long"),
        samples=[
            ([[1, 2, 1, 2, 3], 2], "5 single slots, 4 pairs, 2 triples ([1,2,1] and [2,1,2]) and 1 run of four ([1,2,1,2]): 12 in total. Anything containing 1,2,3 together is not calm."),
            ([[4, 4, 4], 1], "Every one of the 6 runs uses one id."),
        ],
        hidden=lambda rng: [
            [[9], 1],
            [[1, 2, 3, 4], 1],
            [[1, 2, 3, 4], 4],
            [_rl(rng, 30, 1, 4), 2],
            [_rl(rng, 1000, 1, 10), 3],
            [_rl(rng, 100000, 1, 10**9), 1],
            [_rl(rng, 100000, 1, 5), 4],
            [_rl(rng, 100000, 1, 300), 100],
            [_rl(rng, 100000, 1, 1000), 1000],
            [[7] * 100000, 1],
        ],
        reference='''
class Solution:
    def countCalmSegments(self, songs: List[int], k: int) -> int:
        freq = {}
        l = 0
        total = 0
        for r, x in enumerate(songs):
            freq[x] = freq.get(x, 0) + 1
            while len(freq) > k:
                y = songs[l]
                freq[y] -= 1
                if freq[y] == 0:
                    del freq[y]
                l += 1
            total += r - l + 1
        return total
''',
    ),
    problem(
        slug="tight-price-windows",
        title="Tight Price Windows",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["fixed-window", "monotonic-deque"],
        statement="""
A shop records its daily price in `prices`. A block of `k` consecutive days is a **tight** window if the gap between its highest and lowest price is at most `d`.

Return the number of tight windows of length `k`.
""",
        constraints="- `1 <= k <= prices.length <= 10^5`\n- `-10^9 <= prices[i] <= 10^9`\n- `0 <= d <= 2 * 10^9`",
        hints=["Checking every window from scratch costs O(k) each; you need the max and min of a sliding window faster.", "Keep two deques of indices: one with decreasing values (front = max) and one with increasing values (front = min). Drop front indices that have left the window."],
        editorial="Maintain a monotonic decreasing deque for the window maximum and a monotonic increasing deque for the window minimum. Each index enters and leaves each deque once, so the whole scan is O(n). After each step where a full window exists, compare `max - min` with `d`.",
        signature=fn("countTightWindows", [("prices", "int[]"), ("k", "int"), ("d", "int")], "int"),
        samples=[
            ([[3, 5, 4, 9, 10, 8], 3, 2], "[3,5,4] spans 2 and [9,10,8] spans 2; the windows in between span 5 and 6."),
            ([[1, 1, 1], 2, 0], "Both windows have a gap of 0."),
        ],
        hidden=lambda rng: [
            [[5], 1, 0],
            [[1, 10, 1, 10], 2, 8],
            [[1, 10, 1, 10], 2, 9],
            [[-5, -5, -5, -5], 4, 0],
            [_rl(rng, 50, -20, 20), 5, 15],
            [_rl(rng, 1000, -10**9, 10**9), 7, 1500000000],
            [_walk(rng, 100000, 3), 5000, 150],
            [_walk(rng, 100000, 3), 20000, 400],
            [_rl(rng, 100000, -10**9, 10**9), 60000, 2 * 10**9],
            [_walk(rng, 100000, 1), 2, 0],
        ],
        reference='''
class Solution:
    def countTightWindows(self, prices: List[int], k: int, d: int) -> int:
        mx, mn = deque(), deque()
        res = 0
        for i, x in enumerate(prices):
            while mx and prices[mx[-1]] <= x:
                mx.pop()
            mx.append(i)
            while mn and prices[mn[-1]] >= x:
                mn.pop()
            mn.append(i)
            if mx[0] <= i - k:
                mx.popleft()
            if mn[0] <= i - k:
                mn.popleft()
            if i >= k - 1 and prices[mx[0]] - prices[mn[0]] <= d:
                res += 1
        return res
''',
    ),
    problem(
        slug="dual-feed-longest-segment",
        title="Dual Feed Longest Segment",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["variable-window", "two-pointers", "hash-map"],
        statement="""
Two sensors record a category code each second. Arrays `a` and `b` have the same length: `a[i]` and `b[i]` are the codes seen at second `i`.

A contiguous range of seconds is **acceptable** if the first sensor reports at most `p` distinct codes in it **and** the second sensor reports at most `q` distinct codes in it.

Return the length of the longest acceptable range.
""",
        constraints="- `1 <= a.length == b.length <= 10^5`\n- `1 <= a[i], b[i] <= 10^9`\n- `1 <= p, q <= a.length`",
        hints=["Shrinking an acceptable range keeps it acceptable.", "Run a window with one frequency map per sensor; move the left edge while either map has too many keys."],
        editorial="Both limits are monotone under shrinking, so a two-pointer window works. Keep two frequency dictionaries. After extending the right edge, advance the left edge until both `len(freqA) <= p` and `len(freqB) <= q`. The longest window seen is the answer. O(n).",
        signature=fn("longestDualCap", [("a", "int[]"), ("b", "int[]"), ("p", "int"), ("q", "int")], "int"),
        samples=[
            ([[1, 2, 1, 2, 3], [7, 7, 8, 9, 9], 2, 2], "Seconds 0..2 give codes {1,2} and {7,8}. Adding second 3 would make the second sensor show three codes."),
            ([[5, 5], [6, 6], 1, 1], "The whole range uses one code per sensor."),
        ],
        hidden=lambda rng: [
            [[1], [1], 1, 1],
            [[1, 2, 3], [1, 1, 1], 1, 1],
            [[1, 2, 3], [1, 1, 1], 3, 1],
            [_rl(rng, 40, 1, 5), _rl(rng, 40, 1, 5), 3, 2],
            [_rl(rng, 1000, 1, 20), _rl(rng, 1000, 1, 20), 8, 6],
            [_rl(rng, 100000, 1, 10**9), _rl(rng, 100000, 1, 10**9), 3, 3],
            [_rl(rng, 100000, 1, 50), _rl(rng, 100000, 1, 50), 40, 45],
            [_rl(rng, 100000, 1, 6), _rl(rng, 100000, 1, 6), 5, 4],
            [_rl(rng, 100000, 1, 1000), _rl(rng, 100000, 1, 1000), 100000, 400],
            [[3] * 100000, _rl(rng, 100000, 1, 10**9), 1, 100000],
        ],
        reference='''
class Solution:
    def longestDualCap(self, a: List[int], b: List[int], p: int, q: int) -> int:
        fa, fb = {}, {}
        l = 0
        best = 0
        for r in range(len(a)):
            fa[a[r]] = fa.get(a[r], 0) + 1
            fb[b[r]] = fb.get(b[r], 0) + 1
            while len(fa) > p or len(fb) > q:
                x, y = a[l], b[l]
                fa[x] -= 1
                if fa[x] == 0:
                    del fa[x]
                fb[y] -= 1
                if fb[y] == 0:
                    del fb[y]
                l += 1
            if r - l + 1 > best:
                best = r - l + 1
        return best
''',
    ),
    problem(
        slug="best-crew-score",
        title="Best Crew Score",
        difficulty="HARD",
        topics=["sliding-window"],
        tags=["fixed-window", "fenwick-tree", "order-statistics"],
        statement="""
A coach looks at `k` consecutive players from a line-up of `skills`. From each such group she benches the `m` players with the lowest skill (if several players share a skill value, any of them can be benched: only the skill values matter), and the **score** of the group is the total skill of the `k - m` players who remain.

Return the highest score over all groups of `k` consecutive players. Skills may be negative.
""",
        constraints="- `1 <= k <= skills.length <= 30000`\n- `0 <= m < k`\n- `-10^4 <= skills[i] <= 10^4`",
        hints=["The score of a window is its total minus the sum of its `m` smallest values.", "You need the sum of the `m` smallest values of a window that slides by one element per step. Sorting each window is too slow.", "Compress the values to ranks and store counts and sums in a Fenwick tree; add the entering value, remove the leaving one, then descend the tree to collect the `m` smallest."],
        editorial="Score = window sum - (sum of the m smallest values). Keep a Fenwick tree over value ranks holding both the count and the sum of values per rank. Sliding the window is one insertion and one deletion (O(log n) each). To get the sum of the m smallest, descend the tree to the largest prefix whose count is at most m, then add the remaining items at the next value, multiplied by that value. Total O(n log n).",
        signature=fn("bestCrewScore", [("skills", "int[]"), ("k", "int"), ("m", "int")], "int"),
        samples=[
            ([[4, 1, 7, 2, 9], 3, 1], "Windows give 11 (bench 1), 9 (bench 1) and 16 (bench 2); the best is 16."),
            ([[-5, -5, -5], 2, 1], "Each window keeps one -5."),
        ],
        hidden=lambda rng: [
            [[5], 1, 0],
            [[3, -2, 8, 8, -7, 0], 4, 0],
            [[3, -2, 8, 8, -7, 0], 4, 3],
            [[4, 4, 4, 4, 4], 3, 1],
            [_rl(rng, 60, -50, 50), 10, 4],
            [_rl(rng, 1000, -10000, 10000), 100, 30],
            [_rl(rng, 30000, -10000, 10000), 15000, 7000],
            [_rl(rng, 30000, -10000, 10000), 3000, 2999],
            [_rl(rng, 30000, -10000, 10000), 30000, 12345],
            [_rl(rng, 30000, -3, 3), 20000, 9000],
            [_rl(rng, 30000, -10000, 10000), 9000, 0],
        ],
        reference='''
class Solution:
    def bestCrewScore(self, skills: List[int], k: int, m: int) -> int:
        vals = sorted(set(skills))
        rank = {v: i + 1 for i, v in enumerate(vals)}
        size = len(vals)
        cnt = [0] * (size + 1)
        sm = [0] * (size + 1)
        top = 1
        while top * 2 <= size:
            top *= 2

        def upd(i, dc, dv):
            while i <= size:
                cnt[i] += dc
                sm[i] += dv
                i += i & -i

        def smallest(mm):
            pos = c = s = 0
            step = top
            while step:
                nxt = pos + step
                if nxt <= size and c + cnt[nxt] <= mm:
                    pos = nxt
                    c += cnt[nxt]
                    s += sm[nxt]
                step >>= 1
            if c < mm:
                s += (mm - c) * vals[pos]
            return s

        total = 0
        best = None
        for i, x in enumerate(skills):
            upd(rank[x], 1, x)
            total += x
            if i >= k:
                y = skills[i - k]
                upd(rank[y], -1, -y)
                total -= y
            if i >= k - 1:
                score = total - smallest(m)
                if best is None or score > best:
                    best = score
        return best
''',
        time_limit_ms=3000,
    ),
    # ------------------------------------------------------------------ stack
    problem(
        slug="magnet-chain-reduction",
        title="Magnet Chain Reduction",
        difficulty="EASY",
        topics=["stack"],
        tags=["simulation", "array"],
        statement="""
A conveyor belt carries magnets in a row. Each magnet has a non-zero integer charge. Whenever two **neighbouring** magnets have opposite charges of the same size (for example `5` next to `-5`, in either order), they snap together and are removed from the belt; the gap closes and their former neighbours may become adjacent.

Repeat until no more pairs can be removed and return the charges that remain, in their original left-to-right order. The final result does not depend on the order in which pairs are removed.
""",
        constraints="- `0 <= charges.length <= 10^5`\n- `-10^9 <= charges[i] <= 10^9`, `charges[i] != 0`",
        hints=["Process the magnets left to right and keep the survivors so far in a list.", "Compare each new charge with the last survivor only."],
        editorial="Use a stack of survivors. For each charge `c`, if the stack is non-empty and its top equals `-c`, pop it (they annihilate); otherwise push `c`. Each element is pushed and popped at most once: O(n).",
        signature=fn("reduceMagnets", [("charges", "int[]")], "int[]"),
        samples=[
            ([[3, -1, 1, -3, 2]], "-1 and 1 vanish, which makes 3 and -3 neighbours; they vanish too. Only 2 stays."),
            ([[2, 2, -2, -2]], "The inner pair goes, then the outer pair."),
        ],
        hidden=lambda rng: [
            [[]],
            [[7]],
            [[1, 2, 3, -3, -2, -1]],
            [[1, 1, -1, 2, -2, -1]],
            [[_v for _v in _rl(rng, 40, -3, 3) if _v]],
            [[(rng.randint(1, 50)) * rng.choice([-1, 1]) for _ in range(500)]],
            [[rng.choice([-2, -1, 1, 2]) for _ in range(100000)]],
            [[rng.choice([-1, 1]) for _ in range(100000)]],
            [[i + 1 for i in range(50000)] + [-(50000 - i) for i in range(50000)]],
            [[(rng.randint(1, 10**9)) * rng.choice([-1, 1]) for _ in range(100000)]],
        ],
        reference='''
class Solution:
    def reduceMagnets(self, charges: List[int]) -> List[int]:
        st = []
        for c in charges:
            if st and st[-1] == -c:
                st.pop()
            else:
                st.append(c)
        return st
''',
    ),
    problem(
        slug="matching-door-pairs",
        title="Matching Door Pairs",
        difficulty="EASY",
        topics=["stack"],
        tags=["brackets", "string"],
        statement="""
A hallway is described by a string `s` made of the characters `(`, `)`, `[`, `]`, `{` and `}`. Every opening door has exactly one matching closing door of the same kind, and the string is guaranteed to be a correctly nested sequence (each closing door matches the most recent still-open door).

Return an array `partner` of the same length as `s` where `partner[i]` is the index of the door that matches door `i`.
""",
        constraints="- `2 <= s.length <= 10^5`, and `s.length` is even\n- `s` is correctly nested.",
        hints=["Walk through the string and remember the indices of doors that are still open.", "When a closing door arrives, the most recent open index is its partner."],
        editorial="Scan left to right with a stack of open indices. On a closing character pop the top index `j` and set `partner[j] = i` and `partner[i] = j`. O(n).",
        signature=fn("matchDoors", [("s", "string")], "int[]"),
        samples=[
            ([ "([]){}" ], "0 matches 3, the inner pair 1/2, and the last pair 4/5: [3,2,1,0,5,4]."),
            ([ "()" ], "The only pair."),
        ],
        hidden=lambda rng: [
            ["()"],
            ["{}[]()"],
            ["{[()]}"],
            [_bracket_string(rng, 20)],
            [_bracket_string(rng, 1000)],
            [_bracket_string(rng, 100000)],
            [_bracket_string(rng, 100000, 0.7)],
            ["(" * 50000 + ")" * 50000],
            ["[]" * 50000],
            ["{" * 25000 + "()" * 25000 + "}" * 25000],
        ],
        reference='''
class Solution:
    def matchDoors(self, s: str) -> List[int]:
        partner = [0] * len(s)
        st = []
        for i, c in enumerate(s):
            if c in "([{":
                st.append(i)
            else:
                j = st.pop()
                partner[i] = j
                partner[j] = i
        return partner
''',
    ),
    problem(
        slug="skyline-sightline-counts",
        title="Skyline Sightline Counts",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["monotonic-stack", "array"],
        statement="""
Buildings stand in a row from left to right with the given `heights`. A lamp on top of building `i` looks to the **right**. From there it sees building `j > i` if `heights[j]` is strictly greater than the height of every building strictly between `i` and `j` (a building next to `i` is always seen).

Return an array `seen` where `seen[i]` is the number of buildings the lamp on building `i` can see. The height of building `i` itself does not matter.
""",
        constraints="- `1 <= heights.length <= 10^5`\n- `1 <= heights[i] <= 10^9`",
        hints=["The buildings seen from `i` are exactly the left-to-right records of the sub-row starting at `i + 1`.", "Process buildings from right to left while keeping the records as a stack whose heights increase towards the bottom.", "When you move to building `i`, `seen[i]` is the stack size; afterwards pop every record not taller than `heights[i]` and push `heights[i]`."],
        editorial="Sweep from right to left with a stack that stores the visible buildings from the current position, with the nearest one on top. The answer for `i` is the stack size before handling `i`. To prepare for `i - 1`, pop all stack entries with height `<= heights[i]` (they become hidden behind `i`) and push `i`. Each building is pushed and popped once: O(n).",
        signature=fn("sightCounts", [("heights", "int[]")], "int[]"),
        samples=[
            ([[4, 2, 3, 1, 5]], "From the first lamp the records are 2, 3, 5 (the 1 is hidden behind 3): 3 buildings."),
            ([[2, 2, 2]], "Equal heights hide each other: the first lamp sees only the next building."),
        ],
        hidden=lambda rng: [
            [[8]],
            [[1, 2, 3, 4, 5]],
            [[5, 4, 3, 2, 1]],
            [[3, 3, 3, 3]],
            [_rl(rng, 30, 1, 10)],
            [_rl(rng, 1000, 1, 10**9)],
            [_rl(rng, 100000, 1, 10**9)],
            [_rl(rng, 100000, 1, 5)],
            [list(range(1, 100001))],
            [list(range(100000, 0, -1))],
            [[1 + (i % 7) * 100 + i // 7 for i in range(100000)]],
        ],
        reference='''
class Solution:
    def sightCounts(self, heights: List[int]) -> List[int]:
        n = len(heights)
        seen = [0] * n
        st = []
        for i in range(n - 1, -1, -1):
            seen[i] = len(st)
            while st and st[-1] <= heights[i]:
                st.pop()
            st.append(heights[i])
        return seen
''',
    ),
    problem(
        slug="folded-message-kth-letter",
        title="Folded Message Kth Letter",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["parsing", "nested-structure"],
        statement="""
A message is stored in a folded form. Lowercase letters stand for themselves, and `m[body]` (a positive integer `m` followed by a bracketed body) means that the unfolded body is repeated `m` times. Folds can be nested, for example `2[a3[bc]]` unfolds to `abcbcbcabcbcbc`.

Given the folded string and a position `k` (1-indexed), return the letter at position `k` of the fully unfolded message, as a one-character string. The unfolded message may be astronomically long, so do not build it.
""",
        constraints="- `1 <= folded.length <= 10^5`\n- Repeat counts are integers from `1` to `9`.\n- The folded string is valid and its unfolded length is at most `10^12`.\n- `1 <= k <= min(unfolded length, 10^9)`",
        hints=["Compute, for every fold, the length of one copy of its body, without expanding anything.", "To find position `k` inside a fold, reduce `k - 1` modulo the length of one body copy and descend into the body.", "Use an explicit stack when parsing so deeply nested input does not overflow the call stack."],
        editorial="Parse with a stack of frames: each frame holds the items of the current body (letters, or folds with their repeat count, body length and body items). Closing a bracket pops a frame and records the fold in its parent along with its total unfolded length. Then answer the query by descending from the root: scan the items of a frame subtracting their total lengths until `k` lands inside one; for a fold, take `k mod bodyLength` and continue inside its body. Total work is linear in the folded string.",
        signature=fn("kthLetter", [("folded", "string"), ("k", "int")], "string"),
        samples=[
            (["2[ab]c", 5], "The unfolded text is ababc, whose 5th letter is c."),
            (["2[a3[bc]]", 8], "Each outer copy is abcbcbc (7 letters), so position 8 is the 'a' that starts the second copy."),
        ],
        hidden=lambda rng: [
            ["a", 1],
            ["9[z]", 9],
            ["ab3[cd]ef", 6],
            ["1[1[1[q]]]", 1],
            _folded_case(rng, 2, 1, 10**4),
            _folded_case(rng, 4, 10**5, 10**12),
            _folded_case(rng, 5, 10**6, 10**12),
            _folded_wide(rng, 400),
            _folded_wide(rng, 3000),
            ["9[" * 11 + "a9[b]" + "]" * 11, 10**9],
            ["1[" * 30000 + "xyz" + "]" * 30000, 2],
            ["abc" * 30000, 90000],
        ],
        reference='''
class Solution:
    def kthLetter(self, folded: str, k: int) -> str:
        # item: (total_length, body_length, payload) ; payload is a letter or a list of items
        stack = [[]]
        mults = []
        i, n = 0, len(folded)
        while i < n:
            c = folded[i]
            if c.isdigit():
                j = i
                while folded[j].isdigit():
                    j += 1
                mults.append(int(folded[i:j]))
                stack.append([])
                i = j + 1
                continue
            if c == "]":
                body = stack.pop()
                m = mults.pop()
                blen = sum(it[0] for it in body)
                stack[-1].append((m * blen, blen, body))
            else:
                stack[-1].append((1, 0, c))
            i += 1
        frame = stack[0]
        pos = k - 1
        while True:
            for total, blen, payload in frame:
                if pos < total:
                    if blen == 0:
                        return payload
                    pos %= blen
                    frame = payload
                    break
                pos -= total
''',
    ),
    problem(
        slug="nested-call-calculator",
        title="Nested Call Calculator",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["parsing", "expression"],
        statement="""
A tiny calculator language has integer literals and four functions, written as `name(arg, arg, ...)` with no spaces:

- `sum(...)`: the sum of its arguments (two or more),
- `max(...)`: the largest argument (two or more),
- `min(...)`: the smallest argument (two or more),
- `neg(x)`: the negation of its single argument `x`.

Arguments are literals (optionally with a leading `-`) or further calls, nested arbitrarily deep. Given a valid expression, return its value. The input may be a single literal.
""",
        constraints="- `1 <= expr.length <= 10^5`\n- Literals have absolute value at most `1000`.\n- The expression is valid and every intermediate and final value fits in a 32-bit signed integer.",
        hints=["A call is finished when its closing bracket arrives, so hold the calls that are still open.", "Keep a stack of `(function name, list of argument values so far)`. A finished value is appended to the argument list of the call below it.", "Nesting can be tens of thousands deep, so avoid plain recursion."],
        editorial="Scan once. A name followed by `(` pushes a frame with an empty argument list. A literal is appended to the top frame's list. On `)`, pop the frame, reduce its arguments with its function, and append the result to the frame below (or return it if the stack is empty). Commas are ignored. O(n).",
        signature=fn("evalCalls", [("expr", "string")], "int"),
        samples=[
            (["sum(3,max(4,neg(9)),min(7,2))"], "3 + max(4, -9) + min(7, 2) = 3 + 4 + 2 = 9."),
            (["neg(-5)"], "Negating -5 gives 5."),
        ],
        hidden=lambda rng: [
            ["42"],
            ["-17"],
            ["max(-3,-8)"],
            ["sum(1,2,3,4,5)"],
            ["min(sum(4,5),neg(max(2,3)),7)"],
            [_calls_bounded(rng, 4)],
            [_calls_bounded(rng, 6)],
            [_calls_bounded(rng, 7)],
            ["neg(" * 19000 + "5" + ")" * 19000],
            [_calls_chain(rng, 6000)],
            ["sum(" + ",".join("max(%d,%d)" % (rng.randint(-1000, 1000), rng.randint(-1000, 1000)) for _ in range(6000)) + ")"],
        ],
        reference='''
class Solution:
    def evalCalls(self, expr: str) -> int:
        stack = []
        result = None
        i, n = 0, len(expr)

        def put(v):
            nonlocal result
            if stack:
                stack[-1][1].append(v)
            else:
                result = v

        while i < n:
            c = expr[i]
            if c.isalpha():
                j = i
                while expr[j] != "(":
                    j += 1
                stack.append([expr[i:j], []])
                i = j + 1
            elif c == "," :
                i += 1
            elif c == ")":
                name, args = stack.pop()
                if name == "sum":
                    v = sum(args)
                elif name == "max":
                    v = max(args)
                elif name == "min":
                    v = min(args)
                else:
                    v = -args[0]
                put(v)
                i += 1
            else:
                j = i + 1
                while j < n and expr[j].isdigit():
                    j += 1
                put(int(expr[i:j]))
                i = j
        return result
''',
    ),
    problem(
        slug="balance-tape-longest-run",
        title="Balance Tape Longest Run",
        difficulty="HARD",
        topics=["stack", "dynamic-programming"],
        tags=["design", "brackets", "undo"],
        statement="""
Design a tape that holds a string of `(` and `)` characters and supports undo-style editing. Implement `BalanceTape`:

- `BalanceTape()` creates an empty tape.
- `append(ch)` adds `ch` (`(` or `)`) at the right end of the tape.
- `erase()` removes the rightmost character. It is only called on a non-empty tape.
- `longestBalanced()` returns the length of the longest **contiguous** substring of the current tape that is a correctly balanced bracket sequence (the empty substring counts, so the answer is 0 at minimum).

Every operation must run in amortised O(1). Tests list the operations with their arguments; the expected output lists each operation's return value (`null` for operations that return nothing).
""",
        constraints="- At most `6 * 10^4` calls in total.\n- `ch` is `(` or `)`.",
        hints=["First solve the static version: the longest balanced substring ending at each position, using a stack of unmatched `(` indices.", "Store, for every position, the length of the longest balanced substring ending there and the best so far over the whole prefix; the answer to a query is the last stored best.", "To support `erase`, remember what each append changed in the stack (an index popped or pushed) and undo exactly that."],
        editorial="Keep the characters, a stack of unmatched `(` indices, `endAt[i]` = longest balanced substring ending at `i`, and `best[i]` = max of `endAt` over the prefix `0..i`. Appending `(` pushes its index and sets `endAt = 0`. Appending `)` with a non-empty stack pops an index `j` and sets `endAt[i] = i - j + 1 + endAt[j - 1]`; with an empty stack it sets `endAt = 0`. Record the popped index (or none). `erase` removes the last character and reverses its stack change: for `(` pop its index, for `)` push the recorded index back. `longestBalanced` returns `best[-1]`. All operations are O(1).",
        signature=cls("BalanceTape", [], [("append", [("ch", "char")], "void"), ("erase", [], "void"), ("longestBalanced", [], "int")]),
        samples=[
            ([["BalanceTape", "append", "append", "append", "longestBalanced", "append", "longestBalanced", "erase", "longestBalanced"], [[], ["("], ["("], [")"], [], [")"], [], [], []]], "The tape goes (  ->  ((  ->  (()  (longest 2)  ->  (())  (longest 4)  -> back to (()  (longest 2)."),
            ([["BalanceTape", "append", "append", "append", "longestBalanced", "erase", "erase", "longestBalanced"], [[], [")"], ["("], [")"], [], [], [], []]], "The tape )() has a balanced run of length 2; after two erases only ) remains, so the answer is 0."),
        ],
        hidden=lambda rng: [
            [["BalanceTape", "longestBalanced"], [[], []]],
            [["BalanceTape", "append", "longestBalanced", "erase", "longestBalanced"], [[], ["("], [], [], []]],
            _tape_ops(rng, 30),
            _tape_ops(rng, 300, 0.55, 0.2),
            _tape_ops(rng, 5000, 0.5, 0.2),
            _tape_ops(rng, 60000, 0.55, 0.2, 0.55),
            _tape_ops(rng, 60000, 0.6, 0.15, 0.5, pattern="(()"),
            _tape_ops(rng, 60000, 0.52, 0.3, 0.5, pattern="()()()(("),
            _tape_ops(rng, 60000, 0.7, 0.1, 0.5, pattern="((((())))"),
            _tape_ops(rng, 60000, 0.9, 0.05, 0.5),
        ],
        reference='''
class BalanceTape:
    def __init__(self):
        self.chars = []
        self.open = []
        self.end_at = []
        self.best = []
        self.popped = []

    def append(self, ch: str) -> None:
        i = len(self.chars)
        self.chars.append(ch)
        if ch == "(":
            self.open.append(i)
            self.end_at.append(0)
            self.popped.append(-1)
        elif self.open:
            j = self.open.pop()
            prev = self.end_at[j - 1] if j > 0 else 0
            self.end_at.append(i - j + 1 + prev)
            self.popped.append(j)
        else:
            self.end_at.append(0)
            self.popped.append(-1)
        top = self.best[-1] if self.best else 0
        self.best.append(max(top, self.end_at[-1]))

    def erase(self) -> None:
        ch = self.chars.pop()
        j = self.popped.pop()
        if ch == "(":
            self.open.pop()
        elif j >= 0:
            self.open.append(j)
        self.end_at.pop()
        self.best.pop()

    def longestBalanced(self) -> int:
        return self.best[-1] if self.best else 0
''',
    ),
]
