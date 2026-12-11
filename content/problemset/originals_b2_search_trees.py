"""
CodeForge originals, batch 2: binary search, linked lists, trees, tries.
"""
from cf import problem, fn, cls, ints, distinct, random_tree, bst, chain_tree


# ---------------------------------------------------------------------------
# generators
# ---------------------------------------------------------------------------
def _closest_case(rng, n, q, lo, hi):
    w = sorted(rng.randint(lo, hi) for _ in range(n))
    t = [rng.randint(lo - 10, hi + 10) for _ in range(q)]
    return [w, t]


def _closest_cases(rng):
    return [
        [[5], [5, 4, 6, -100]],
        [[2, 6], [4, 3, 5, 0, 9]],
        [[1, 1, 1, 1], [1, 0, 2]],
        _closest_case(rng, 30, 30, -20, 20),
        _closest_case(rng, 2000, 2000, -1000, 1000),
        _closest_case(rng, 50000, 50000, -10**9, 10**9),
        _closest_case(rng, 50000, 50000, 0, 50),
        [list(range(0, 100000, 2)), [rng.randrange(0, 100000) for _ in range(50000)]],
    ]


def _beacon_cases(rng):
    return [
        [[1], 1],
        [[7], 5],
        [[2, 3], 7],
        [[4, 4, 4], 9],
        [[5, 3, 8, 1000], 40],
        [[rng.randint(1, 50) for _ in range(30)], 500],
        [[rng.randint(1, 10**6) for _ in range(2000)], 10**9],
        [[10**6] * 20000, 10**9],
        [[rng.randint(1, 10**6) for _ in range(20000)], 10**9],
        [[rng.randint(900000, 10**6) for _ in range(20000)], 999999937],
        [[10**6], 10**9],
        [[1, 10**6, 10**6], 10**9],
    ]


def _hill(rng, left_count, right_count, lo, hi):
    left = sorted(rng.sample(range(lo, hi + 1), left_count))
    peak = left[-1]
    right_count = min(right_count, peak - lo)
    right = sorted(rng.sample(range(lo, peak), right_count), reverse=True) if right_count > 0 else []
    return left + right


def _hill_case(rng, left_count, right_count, lo, hi, q):
    h = _hill(rng, left_count, right_count, lo, hi)
    bands = []
    for _ in range(q):
        a, b = rng.randint(lo - 5, hi + 5), rng.randint(lo - 5, hi + 5)
        bands.append([min(a, b), max(a, b)])
    return [h, bands]


def _hill_cases(rng):
    return [
        [[4], [[4, 4], [5, 9], [0, 3]]],
        [[1, 2, 3, 4], [[1, 4], [2, 3], [5, 6], [0, 1]]],
        [[9, 7, 4, 1], [[1, 9], [5, 8], [2, 3]]],
        [[1, 5, 9, 6, 2], [[2, 6], [9, 9], [3, 4], [0, 100]]],
        _hill_case(rng, 15, 12, -30, 30, 30),
        _hill_case(rng, 1000, 700, -5000, 5000, 1000),
        _hill_case(rng, 25000, 24999, -10**9, 10**9, 50000),
        _hill_case(rng, 50000, 0, -10**9, 10**9, 50000),
        _hill_case(rng, 1, 49999, -10**9, 10**9, 50000),
        _hill_case(rng, 30000, 20000, 0, 10**5 + 7, 50000),
    ]


def _runs_values(rng, n, lo, hi, max_run):
    out = []
    while len(out) < n:
        v = rng.randint(lo, hi)
        out.extend([v] * min(rng.randint(1, max_run), n - len(out)))
    return out


def _run_cases(rng):
    return [
        [[]],
        [[3]],
        [[2, 2]],
        [[1, 2, 3, 4]],
        [[5, 5, 5, 5, 5]],
        [[-1, -1, 4, 4, 4, -1, 0, 0]],
        [_runs_values(rng, 40, -5, 5, 4)],
        [_runs_values(rng, 5000, -1000, 1000, 10)],
        [_runs_values(rng, 50000, -1000, 1000, 1000)],
        [_runs_values(rng, 50000, -1000, 1000, 1)],
        [[1000] * 50000],
    ]


def _block_cases(rng):
    return [
        [[], 3],
        [[7], 1],
        [[1, 2, 3, 4, 5, 6], 2],
        [[1, 2, 3, 4, 5, 6, 7], 3],
        [[1, 2, 3], 10],
        [ints(rng, 30, -50, 50), 4],
        [ints(rng, 1000, -10**9, 10**9), 1],
        [ints(rng, 1000, -10**9, 10**9), 37],
        [ints(rng, 50000, -10**9, 10**9), 300],
        [ints(rng, 50000, -10**9, 10**9), 7],
        [ints(rng, 50000, -10**9, 10**9), 50000],
        [ints(rng, 50000, -10**9, 10**9), 49999],
    ]


def _shadow_cases(rng):
    return [
        [[], 2],
        [[4], 3],
        [[1, 2, 3, 4], 1],
        [[4, 3, 2, 1], 5],
        [[3, 1, 2, 5, 1, 1, 4], 2],
        [[2, 2, 2, 2], 3],
        [ints(rng, 40, 0, 9), 3],
        [ints(rng, 2000, -100, 100), 10],
        [ints(rng, 100000, -10**9, 10**9), 50000],
        [ints(rng, 100000, -10**9, 10**9), 1],
        [list(range(100000, 0, -1)), 100000],
        [ints(rng, 100000, 0, 5), 20000],
        [list(range(100000)), 3],
    ]


def _parent_tree(rng, n, mode="rand"):
    par = [-1] * n
    for i in range(1, n):
        if mode == "chain":
            par[i] = i - 1
        elif mode == "star":
            par[i] = 0
        elif mode == "wide":
            par[i] = rng.randint(0, i - 1)
        else:
            par[i] = rng.randint(max(0, i - 30), i - 1)
    perm = list(range(n))
    rng.shuffle(perm)
    out = [0] * n
    for i in range(n):
        out[perm[i]] = -1 if par[i] == -1 else perm[par[i]]
    return out


def _cluster_case(rng, n, k, lo, hi, mode="rand"):
    return [_parent_tree(rng, n, mode), ints(rng, n, lo, hi), k]


def _cluster_cases(rng):
    return [
        [[-1], [5], 1],
        [[-1, 0, 0], [-4, 3, 2], 3],
        [[2, 2, -1, 0], [4, -9, 1, 8], 4],
        _cluster_case(rng, 12, 5, -10, 10),
        _cluster_case(rng, 15, 15, -10, 10, "wide"),
        _cluster_case(rng, 40, 1, -100, 100),
        _cluster_case(rng, 60, 9, -100, 100, "wide"),
        _cluster_case(rng, 300, 100, -50, 100),
        _cluster_case(rng, 1500, 1500, -100, 100, "wide"),
        _cluster_case(rng, 1500, 700, -100, 100),
        _cluster_case(rng, 1500, 1500, -100, 100, "chain"),
        _cluster_case(rng, 1500, 1000, -100, -1, "wide"),
        _cluster_case(rng, 1500, 800, -30, 100, "star"),
    ]


def _hue_cases(rng):
    return [
        [[]],
        [[5]],
        [[1, 1, 1]],
        [[1, 2, 1, 3, 2, 3]],
        [random_tree(rng, 25, 0, 4)],
        [random_tree(rng, 800, 0, 30)],
        [bst(rng, distinct(rng, 3000, -10000, 10000))],
        [random_tree(rng, 10000, -10000, 10000)],
        [random_tree(rng, 10000, 0, 6)],
        [chain_tree([7] * 10000, "r")],
        [chain_tree(distinct(rng, 10000, -10000, 10000), "l")],
        [chain_tree([i % 100 for i in range(10000)], "r")],
    ]


def _parity_cases(rng):
    return [
        [[]],
        [[-5]],
        [[1, 2, 3, 4, 5]],
        [random_tree(rng, 20, -100, 100)],
        [random_tree(rng, 700, -10000, 10000)],
        [bst(rng, distinct(rng, 3000, -10000, 10000))],
        [random_tree(rng, 10000, -10000, 10000)],
        [chain_tree(ints(rng, 10000, -10000, 10000), "r")],
        [chain_tree([10000] * 10000, "l")],
        [chain_tree([10000 if i % 2 == 0 else -10000 for i in range(10000)], "r")],
    ]


def _alpha_words(rng, n, alpha, lo, hi, stems=()):
    out = []
    for _ in range(n):
        tail = "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))
        out.append((rng.choice(stems) if stems else "") + tail)
    return out


def _prefix_queries(rng, n, q, alpha, lo, hi, stems=()):
    words = _alpha_words(rng, n, alpha, lo, hi, stems)
    qs = []
    for _ in range(q):
        a, b = rng.randrange(n), rng.randrange(n)
        qs.append([min(a, b), max(a, b)])
    return [words, qs]


def _prefix_cases(rng):
    big_stems = ["abababab", "abababba", "aaaaaaaa"]
    long_same = ["abcdefghij" * 3] * 30000
    return [
        [["flower", "flow", "flight"], [[0, 1], [0, 2], [1, 1], [1, 2]]],
        [["a"], [[0, 0]]],
        [["ab", "ab", "ab"], [[0, 2]]],
        _prefix_queries(rng, 30, 40, "ab", 0, 5, ["a", "ab"]),
        _prefix_queries(rng, 1000, 1000, "abc", 1, 12, ["ab", "abc", "b"]),
        _prefix_queries(rng, 30000, 50000, "ab", 1, 12, big_stems),
        _prefix_queries(rng, 30000, 50000, "abcdefghijklmnopqrstuvwxyz", 1, 28),
        [long_same, [[rng.randrange(0, 15000), rng.randrange(15000, 30000)] for _ in range(50000)]],
        [long_same[:29999] + ["abcdefghijklmnopqrstuvwxyz"], [[0, 29999], [0, 29998], [29999, 29999], [5, 29999]]],
    ]


def _tally_ops(words, stream):
    ops, args = ["KeywordTally"], [[words]]
    for ch in stream:
        ops.append("push")
        args.append([ch])
    return [ops, args]


def _tally_cases(rng):
    def rand_words(n, alpha, lo, hi):
        s = set()
        tries = 0
        while len(s) < n and tries < n * 20:
            tries += 1
            s.add("".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi))))
        out = sorted(s)
        rng.shuffle(out)
        return out

    unary = ["a" * L for L in range(1, 441)]
    rng.shuffle(unary)
    return [
        _tally_ops(["ab", "b", "cab"], "ab" + "cab" + "b"),
        _tally_ops(["a"], "aaaa"),
        _tally_ops(["abc", "bc", "c", "xyz"], "zabcabc"),
        _tally_ops(rand_words(20, "ab", 1, 5), "".join(rng.choice("ab") for _ in range(60))),
        _tally_ops(rand_words(300, "abc", 1, 8), "".join(rng.choice("abc") for _ in range(2000))),
        _tally_ops(rand_words(3000, "ab", 1, 20), "".join(rng.choice("ab") for _ in range(30000))),
        _tally_ops(unary, "a" * 60000),
        _tally_ops(unary, "".join("a" if rng.random() < 0.995 else "b" for _ in range(60000))),
        _tally_ops(rand_words(2000, "abcdefghijklmnopqrstuvwxyz", 1, 6), "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(50000))),
        _tally_ops(["b" * 900 + "a", "a" * 900, "a" * 450, "ba"], ("a" * 900 + "b" * 900 + "a") * 30),
    ]


PROBLEMS = [
    # ------------------------------------------------------------ binary search
    problem(
        slug="closest-calibration-weights",
        title="Closest Calibration Weights",
        difficulty="EASY",
        topics=["binary-search"],
        tags=["sorted-array", "lower-bound"],
        statement="""
A lab owns a set of calibration weights, given in non-decreasing order in `weights` (duplicates are possible). For each value in `targets`, the technician wants the owned weight whose value is **closest** to the target, measured by absolute difference.

If two different weight values are equally close, choose the **smaller** one. Return an array holding the chosen weight for every target, in the same order as `targets`.
""",
        constraints="- `1 <= weights.length <= 5 * 10^4`\n- `1 <= targets.length <= 5 * 10^4`\n- `-10^9 <= weights[i], targets[j] <= 10^9`\n- `weights` is sorted in non-decreasing order.",
        hints=["Where would the target be inserted to keep the array sorted? Only the weights right before and right after that spot can be the best answer.", "Compare the two candidates by distance, preferring the smaller weight on a tie. Watch out for the ends of the array."],
        editorial="For each target use binary search (`bisect_left`) to find the first weight that is not smaller than the target. The answer is either that weight or the one just before it; pick the nearer, preferring the lower on ties. O((n + q) log n). Differences can reach 2*10^9, so use 64-bit arithmetic in languages with 32-bit ints.",
        signature=fn("closestWeights", [("weights", "int[]"), ("targets", "int[]")], "int[]"),
        samples=[
            ([[2, 6], [4, 3, 5, 0, 9]], "Target 4 is 2 away from both 2 and 6, so the smaller (2) wins. 3 -> 2, 5 -> 6, 0 -> 2, 9 -> 6."),
            ([[5], [5, 4, 6]], "With a single weight every target maps to it."),
        ],
        hidden=_closest_cases,
        reference='''
from bisect import bisect_left
class Solution:
    def closestWeights(self, weights: List[int], targets: List[int]) -> List[int]:
        n = len(weights)
        out = []
        for t in targets:
            i = bisect_left(weights, t)
            if i == 0:
                out.append(weights[0])
            elif i == n:
                out.append(weights[-1])
            else:
                lo, hi = weights[i - 1], weights[i]
                out.append(lo if t - lo <= hi - t else hi)
        return out
''',
    ),
    problem(
        slug="kth-beacon-flash",
        title="Kth Beacon Flash",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["answer-search", "counting"],
        statement="""
A harbour has `n` beacons. Beacon `i` flashes at minutes `periods[i], 2 * periods[i], 3 * periods[i], ...` (every `periods[i]` minutes, starting at that minute). Several beacons may flash during the same minute, and each flash counts separately.

Lay all flashes of all beacons out in time order. Return the minute at which the `k`-th flash happens (if the `k`-th flash shares a minute with others, that minute is still the answer).
""",
        constraints="- `1 <= n <= 20000`\n- `1 <= periods[i] <= 10^6`\n- `1 <= k <= 10^9`",
        hints=["How many flashes have happened by minute `T`? Each beacon contributes `T // period`.", "That count never decreases as `T` grows, so search for the smallest `T` whose count reaches `k`."],
        editorial="Let f(T) = sum(T // p) be the number of flashes up to minute T. f is non-decreasing, and the k-th flash minute is the smallest T with f(T) >= k. Binary search T in [1, min(p) * k]; the upper bound is at most 10^15. O(n log(min(p) * k)). Simulating flashes one by one with a heap would need up to 10^9 steps.",
        signature=fn("kthFlashMinute", [("periods", "int[]"), ("k", "int")], "long"),
        samples=[
            ([[2, 3], 5], "Flashes: 2, 3, 4, 6, 6, 8, ... The fifth is at minute 6."),
            ([[7], 3], "Only multiples of 7: 7, 14, 21."),
        ],
        hidden=_beacon_cases,
        reference='''
from collections import Counter
class Solution:
    def kthFlashMinute(self, periods: List[int], k: int) -> int:
        cnt = list(Counter(periods).items())
        lo, hi = 1, min(periods) * k
        while lo < hi:
            mid = (lo + hi) // 2
            total = 0
            for p, c in cnt:
                total += (mid // p) * c
            if total >= k:
                hi = mid
            else:
                lo = mid + 1
        return lo
''',
    ),
    problem(
        slug="hill-elevation-band-counts",
        title="Hill Elevation Band Counts",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["peak", "counting", "bitonic"],
        statement="""
A trail is surveyed at evenly spaced points and the elevations are stored in `heights`. Going from the start, the elevation rises **strictly** up to a single summit and then falls **strictly** until the end (either side may be empty, so the trail can only rise or only fall; a trail of one point is just a summit).

Each query `[lo, hi]` asks how many survey points have an elevation `h` with `lo <= h <= hi`. Return one count per query, in order. Values on the two sides of the summit may repeat, and each repeated point is counted.
""",
        constraints="- `1 <= heights.length <= 5 * 10^4`\n- `1 <= bands.length <= 5 * 10^4`\n- `-10^9 <= heights[i] <= 10^9`, `-10^9 <= lo <= hi <= 10^9`\n- `heights` is strictly increasing and then strictly decreasing.",
        hints=["Locate the summit first: compare neighbouring points to decide whether you are on the rising or falling side.", "Each side is sorted (one ascending, one descending), so counting values in a band is two binary searches per side."],
        editorial="Binary search for the summit index p (the first i with heights[i] > heights[i+1], or the last index). The prefix [0..p] is ascending and the suffix [p+1..] is descending; negate the suffix to make it ascending. For each band count the elements in range on both sides with bisect. O((n + q) log n).",
        signature=fn("countInBands", [("heights", "int[]"), ("bands", "int[][]")], "int[]"),
        samples=[
            ([[1, 5, 9, 6, 2], [[2, 6], [9, 9], [0, 100]]], "Elevations 5, 6 and 2 lie in [2,6]; only 9 in [9,9]; all five in [0,100]."),
            ([[3, 2, 1], [[2, 3]]], "A trail that only falls: 3 and 2 are in range."),
        ],
        hidden=_hill_cases,
        reference='''
from bisect import bisect_left, bisect_right
class Solution:
    def countInBands(self, heights: List[int], bands: List[List[int]]) -> List[int]:
        n = len(heights)
        lo, hi = 0, n - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if heights[mid] < heights[mid + 1]:
                lo = mid + 1
            else:
                hi = mid
        up = heights[: lo + 1]
        down = [-x for x in heights[lo + 1:]]
        out = []
        for a, b in bands:
            c = bisect_right(up, b) - bisect_left(up, a)
            c += bisect_right(down, -a) - bisect_left(down, -b)
            out.append(c)
        return out
''',
    ),
    # ------------------------------------------------------------ linked lists
    problem(
        slug="run-sum-list",
        title="Collapse Runs into Sums",
        difficulty="EASY",
        topics=["linked-list"],
        tags=["in-place", "runs"],
        statement="""
A sensor log is stored as a singly linked list. Each maximal block of **consecutive nodes with the same value** is called a run. Replace every run by a single node whose value is the **sum** of the values in that run. Runs keep their original order, and different runs that merely have the same value (but are separated by other values) stay separate.

Return the head of the resulting list. An empty list stays empty.
""",
        constraints="- `0 <= number of nodes <= 5 * 10^4`\n- `-1000 <= Node.val <= 1000`",
        hints=["Walk the list once, keeping the node that starts the current run.", "While the next node equals the run's value, add it to the sum and skip it."],
        editorial="Scan with a pointer `cur`. For each run, remember its value v and count its length c, then store v * c in `cur` and link `cur.next` to the first node after the run. O(n) time, O(1) extra space.",
        signature=fn("collapseRuns", [("head", "ListNode")], "ListNode"),
        samples=[
            ([[2, 2, 5, 2, 2, 2]], "Runs: [2,2] -> 4, [5] -> 5, [2,2,2] -> 6, giving 4, 5, 6."),
            ([[1, 2, 3]], "No run longer than one node: unchanged."),
        ],
        hidden=_run_cases,
        reference='''
class Solution:
    def collapseRuns(self, head: Optional[ListNode]) -> Optional[ListNode]:
        cur = head
        while cur:
            v = cur.val
            total = v
            nxt = cur.next
            while nxt and nxt.val == v:
                total += v
                nxt = nxt.next
            cur.val = total
            cur.next = nxt
            cur = nxt
        return head
''',
    ),
    problem(
        slug="staggered-block-rotation",
        title="Staggered Block Rotation",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["in-place", "blocks"],
        statement="""
Cut a linked list into consecutive blocks of `k` nodes, starting from the head. The final block may be shorter (it has `m < k` nodes); every other block has exactly `k`.

Number the blocks `0, 1, 2, ...`. Rotate block number `j` **to the right** by `j` positions, where positions wrap around inside the block: rotating right by one moves the block's last node to the front. A rotation by `j` in a block of `m` nodes is the same as a rotation by `j mod m`.

Return the head of the rearranged list.
""",
        constraints="- `0 <= number of nodes <= 5 * 10^4`\n- `1 <= k <= 5 * 10^4`\n- `-10^9 <= Node.val <= 10^9`",
        hints=["Handle one block at a time and reduce the rotation amount modulo the block's real length.", "Rotating right by r means the last r nodes of the block become its first r nodes."],
        editorial="Process blocks left to right. For block j with m nodes, compute r = j mod m; if r is zero leave it, otherwise cut the block after m - r nodes and move the tail piece in front of the head piece, then connect to the next block. O(n) total time because each block is touched a constant number of times.",
        signature=fn("rotateBlocks", [("head", "ListNode"), ("k", "int")], "ListNode"),
        samples=[
            ([[1, 2, 3, 4, 5, 6, 7], 3], "Blocks [1,2,3], [4,5,6], [7]. Block 0 stays; block 1 rotates right by 1 -> [6,4,5]; block 2 has one node. Result 1,2,3,6,4,5,7."),
            ([[1, 2, 3, 4, 5, 6], 2], "Blocks [1,2], [3,4], [5,6]; block 1 -> [4,3]; block 2 shifts by 2 = full turn, unchanged. Result 1,2,4,3,5,6."),
        ],
        hidden=_block_cases,
        reference='''
class Solution:
    def rotateBlocks(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        vals = []
        cur = head
        while cur:
            vals.append(cur.val)
            cur = cur.next
        res = []
        j = 0
        for s in range(0, len(vals), k):
            block = vals[s:s + k]
            r = j % len(block)
            if r:
                block = block[-r:] + block[:-r]
            res.extend(block)
            j += 1
        cur = head
        for v in res:
            cur.val = v
            cur = cur.next
        return head
''',
    ),
    problem(
        slug="shadowed-nodes-removal",
        title="Remove Shadowed Nodes",
        difficulty="MEDIUM",
        topics=["linked-list", "stack"],
        tags=["sliding-window", "monotonic-deque"],
        statement="""
A queue of customers is stored as a linked list, where each node holds a priority value. A customer is **shadowed** if at least one of the next `k` customers behind them in the list has a **strictly greater** priority. (Customers near the end simply have fewer than `k` followers to compare with.)

Remove every shadowed customer. Shadowing is decided on the **original** list, not on the list as it shrinks. Return the head of the remaining list; it may be empty.
""",
        constraints="- `0 <= number of nodes <= 10^5`\n- `1 <= k <= 10^5`\n- `-10^9 <= Node.val <= 10^9`",
        hints=["For each node you need the maximum value among the next `k` nodes: a sliding window moving from the tail towards the head.", "A monotonic deque (or comparing against the window maximum) gives O(1) amortised per node."],
        editorial="Copy the values into an array and sweep from right to left, maintaining a deque of indices whose values are decreasing; the front is the maximum of the window i+1..i+k. Node i survives iff its value is >= that maximum (or the window is empty). Then relink the survivors. O(n) time. The naive O(n*k) scan is too slow when both are large.",
        signature=fn("removeShadowed", [("head", "ListNode"), ("k", "int")], "ListNode"),
        samples=[
            ([[3, 1, 2, 5, 1, 1, 4], 2], "3 sees 1,2 -> survives; 1 sees 2 -> removed; 2 sees 5 -> removed; 5 survives; 1 sees 1,4 -> removed; 1 sees 4 -> removed; 4 survives. Result 3,5,4."),
            ([[2, 2, 2], 5], "Equal values never shadow each other."),
        ],
        hidden=_shadow_cases,
        reference='''
from collections import deque
class Solution:
    def removeShadowed(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        nodes = []
        cur = head
        while cur:
            nodes.append(cur)
            cur = cur.next
        n = len(nodes)
        keep = [True] * n
        dq = deque()
        for i in range(n - 1, -1, -1):
            while dq and dq[0] > i + k:
                dq.popleft()
            if dq and nodes[dq[0]].val > nodes[i].val:
                keep[i] = False
            while dq and nodes[dq[-1]].val <= nodes[i].val:
                dq.pop()
            dq.append(i)
        dummy = ListNode(0)
        tail = dummy
        for i in range(n):
            if keep[i]:
                tail.next = nodes[i]
                tail = nodes[i]
        tail.next = None
        return dummy.next
''',
    ),
    # ------------------------------------------------------------------ trees
    problem(
        slug="parity-level-gap",
        title="Parity Level Gap",
        difficulty="EASY",
        topics=["trees"],
        tags=["binary-tree", "bfs"],
        statement="""
In a binary tree the root is at depth `0`, its children at depth `1`, and so on.

Let `E` be the sum of all node values at even depths and `O` the sum of all node values at odd depths. Return `E - O`. An empty tree gives `0`.
""",
        constraints="- `0 <= number of nodes <= 10^4`\n- `-10^4 <= node.val <= 10^4`\n- The tree may be one long path.",
        hints=["Keep the depth alongside each node while traversing, or track a running sign that flips with every level.", "Use an explicit stack or queue: a path of 10,000 nodes is too deep for naive recursion in some languages."],
        editorial="Traverse with a stack of (node, sign) pairs; a node adds sign * val to the answer and its children get -sign. O(n) time, O(h) space. The result is at most 10^8 in absolute value, so it fits in 32 bits.",
        signature=fn("parityGap", [("root", "TreeNode")], "int"),
        samples=[
            ([[1, 2, 3, 4, 5]], "Even depths: 1, 4, 5 sum to 10; odd depths: 2, 3 sum to 5. Answer 5."),
            ([[-8]], "Only the root, at depth 0."),
        ],
        hidden=_parity_cases,
        reference='''
class Solution:
    def parityGap(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        total = 0
        stack = [(root, 1)]
        while stack:
            node, s = stack.pop()
            total += s * node.val
            if node.left:
                stack.append((node.left, -s))
            if node.right:
                stack.append((node.right, -s))
        return total
''',
    ),
    problem(
        slug="fresh-hue-nodes",
        title="Fresh Hue Nodes",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["binary-tree", "dfs", "hash-map"],
        statement="""
Every node of a binary tree is painted with a hue, stored as its integer value. A node is **fresh** if its hue does not appear on any of its **proper ancestors** (the nodes strictly above it on the path to the root). The root is always fresh.

Return the number of fresh nodes.
""",
        constraints="- `0 <= number of nodes <= 10^4`\n- `-10^4 <= node.val <= 10^4`\n- The tree may be one long path.",
        hints=["As you walk down a root-to-node path, maintain how many times each hue occurs on the current path.", "When you leave a node (backtrack), undo its contribution. An iterative DFS with enter and exit events does this without recursion."],
        editorial="Iterative DFS with a stack of (node, exiting) entries and a counter map of hues on the current path. On entering a node, it is fresh iff its hue's count is zero; increment the count, push an exit marker, then push the children. On exit decrement the count. O(n) time, O(h) space.",
        signature=fn("countFreshHues", [("root", "TreeNode")], "int"),
        samples=[
            ([[1, 2, 1, 3]], "Root 1 is fresh; its right child 1 repeats the root hue; left child 2 is fresh; 3 under 2 is fresh. Answer 3."),
            ([[4, 4, 4]], "Only the root is fresh."),
        ],
        hidden=_hue_cases,
        reference='''
class Solution:
    def countFreshHues(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        on_path = {}
        fresh = 0
        stack = [(root, False)]
        while stack:
            node, leaving = stack.pop()
            if leaving:
                on_path[node.val] -= 1
                continue
            if on_path.get(node.val, 0) == 0:
                fresh += 1
            on_path[node.val] = on_path.get(node.val, 0) + 1
            stack.append((node, True))
            if node.left:
                stack.append((node.left, False))
            if node.right:
                stack.append((node.right, False))
        return fresh
''',
    ),
    problem(
        slug="budgeted-rooted-cluster",
        title="Budgeted Rooted Cluster",
        difficulty="HARD",
        topics=["trees", "dynamic-programming"],
        tags=["tree-dp", "knapsack"],
        statement="""
A company org chart has `n` people labelled `0..n-1`. `parent[i]` is the direct manager of person `i`; exactly one person (the boss) has `parent[i] = -1`. Person `i` has a score `value[i]`, which may be negative.

A **cluster** is a set of people that contains the boss and is connected through manager links (if a person is in the cluster, so is their manager, unless that person is the boss). Choose a cluster of **at most `k` people** (and at least the boss) so that the sum of the scores is as large as possible, and return that sum.
""",
        constraints="- `1 <= n <= 1500`\n- `1 <= k <= n`\n- `-10^4 <= value[i] <= 10^4`\n- `parent` describes one valid rooted tree.",
        hints=["For each person, compute the best cluster sum rooted at that person for every possible size `j` (using only their subtree).", "Merge children one by one like a knapsack: choosing `t` people from a child's subtree adds `t` to the size. Cap all sizes at `k`.", "Process people from the leaves upwards (reverse BFS order) so that recursion depth is never a problem."],
        editorial="Let dp[u][j] be the best sum of a connected set of exactly j people whose top is u, restricted to u's subtree. Start with dp[u] = [-, value[u]]. For every child c, combine: new[j] = max(dp[u][j], max over t >= 1 of dp[u][j - t] + dp[c][t]) with sizes capped at k. The standard size-bounded merging argument gives O(n * k) total time. The answer is the maximum of dp[boss][1..k]. Trying subsets is exponential.",
        signature=fn("bestCluster", [("parent", "int[]"), ("value", "int[]"), ("k", "int")], "int"),
        samples=[
            ([[-1, 0, 0], [-4, 3, 2], 3], "The boss costs -4, but cluster {0,1,2} is worth 1 and is the best choice of up to 3 people (the boss alone is -4)."),
            ([[2, 2, -1, 0], [4, -9, 1, 8], 4], "Boss is 2 (value 1). Person 0 (4) hangs under 2, person 3 (8) under 0, person 1 (-9) under 2. Best: {2,0,3} = 13."),
        ],
        hidden=_cluster_cases,
        time_limit_ms=3000,
        reference='''
class Solution:
    def bestCluster(self, parent: List[int], value: List[int], k: int) -> int:
        n = len(parent)
        children = [[] for _ in range(n)]
        root = 0
        for i, p in enumerate(parent):
            if p == -1:
                root = i
            else:
                children[p].append(i)
        order = [root]
        for u in order:
            order.extend(children[u])
        dp = {}
        for u in reversed(order):
            cur = [0, value[u]]
            for c in children[u]:
                dc = dp.pop(c)
                size = min(len(cur) - 1 + len(dc) - 1, k)
                new = cur + [None] * (size - (len(cur) - 1))
                for j in range(len(cur), size + 1):
                    new[j] = None
                for j in range(1, len(cur)):
                    a = cur[j]
                    for t in range(1, len(dc)):
                        if j + t > k:
                            break
                        v = a + dc[t]
                        w = new[j + t]
                        if w is None or v > w:
                            new[j + t] = v
                cur = new
            dp[u] = cur
        return max(dp[root][1:])
''',
    ),
    # ------------------------------------------------------------------ tries
    problem(
        slug="range-shared-prefix",
        title="Range Shared Prefix",
        difficulty="MEDIUM",
        topics=["tries", "arrays-hashing"],
        tags=["trie", "lcp", "range-query"],
        statement="""
A catalogue holds `n` product codes (lowercase strings, not necessarily sorted). Each query `[l, r]` (0-indexed, `l <= r`) asks for the length of the **longest common prefix** shared by **all** codes `words[l], words[l + 1], ..., words[r]`. For a single code (`l == r`) that is simply its own length.

Return the answers for all queries in order.
""",
        constraints="- `1 <= n <= 30000`\n- `1 <= words[i].length <= 30`\n- `1 <= queries.length <= 50000`\n- `0 <= l <= r < n`\n- `words[i]` consist of lowercase English letters.",
        hints=["The common prefix of a group never gets longer when you add a word to it.", "It equals the minimum of the prefix lengths shared by each pair of *neighbouring* words in the range.", "Precompute neighbour prefix lengths once, then answer range minimum queries (sparse table or similar)."],
        editorial="Let d[i] = lcp(words[i], words[i+1]) computed in O(total length). The LCP of words[l..r] equals min(d[l..r-1]) because any common prefix of the range is common to every neighbouring pair and conversely a prefix common to all neighbouring pairs is common to all words. Answer range-minimum queries with a sparse table in O(1) each. Equivalently, in the trie of all words the answer is the depth of the lowest common ancestor of the range's words. Comparing every word in the range per query costs O(n * len) per query.",
        signature=fn("sharedPrefixLengths", [("words", "string[]"), ("queries", "int[][]")], "int[]"),
        samples=[
            ([["flower", "flow", "flight"], [[0, 1], [0, 2], [1, 1]]], "flower/flow share 'flow' (4); adding flight cuts it to 'fl' (2); a single word gives its length 4."),
            ([["ab", "ab", "ab"], [[0, 2]]], "Identical words share everything."),
        ],
        hidden=_prefix_cases,
        reference='''
class Solution:
    def sharedPrefixLengths(self, words: List[str], queries: List[List[int]]) -> List[int]:
        n = len(words)
        d = []
        for i in range(n - 1):
            a, b = words[i], words[i + 1]
            m = min(len(a), len(b))
            j = 0
            while j < m and a[j] == b[j]:
                j += 1
            d.append(j)
        table = [d]
        span = 1
        while 2 * span <= len(d):
            prev = table[-1]
            table.append([min(prev[i], prev[i + span]) for i in range(len(prev) - span)])
            span *= 2
        out = []
        for l, r in queries:
            if l == r:
                out.append(len(words[l]))
                continue
            length = r - l
            p = length.bit_length() - 1
            row = table[p]
            out.append(min(row[l], row[r - (1 << p)]))
        return out
''',
    ),
    problem(
        slug="rolling-keyword-tally",
        title="Rolling Keyword Tally",
        difficulty="HARD",
        topics=["tries"],
        tags=["design", "aho-corasick", "stream"],
        statement="""
Design a class `KeywordTally` that watches a stream of lowercase letters.

- `KeywordTally(words)`: `words` is a list of distinct non-empty keywords.
- `push(letter)`: appends one letter to the end of the stream and returns how many keywords are a **suffix** of everything pushed so far (that is, keywords that end exactly at the letter just pushed). If a keyword is also a suffix of another keyword, both are counted.

The stream starts empty; the first `push` is the first letter.
""",
        constraints="- `1 <= words.length <= 10^4`, keywords are distinct\n- `1 <= words[i].length <= 1000`, total length of all keywords `<= 10^5`\n- `letter` is a single lowercase English letter\n- At most `6 * 10^4` calls to `push`",
        hints=["Walking backwards through a trie of reversed keywords works but can cost up to the longest keyword per push.", "Build a trie of the keywords and add 'fallback' links (the longest proper suffix of a node's string that is also a trie prefix). Then each push is amortised O(1).", "Precompute for every node how many keywords end at it or at any node reachable through its fallback chain."],
        editorial="This is the Aho-Corasick automaton. Build a trie of the keywords; compute fail links by BFS (fail[v] is the state for the longest proper suffix of v's string that is a trie node). Let cnt[v] = (1 if a keyword ends at v) + cnt[fail[v]], computed in BFS order. Keep the current state; on push(c) follow fail links until a transition on c exists (or the root), move along it, and return cnt[state]. The amortised cost is O(1) per push and construction is O(total length * alphabet-in-use).",
        signature=cls("KeywordTally", [("words", "string[]")], [("push", [("letter", "string")], "int")]),
        samples=[
            ([["KeywordTally", "push", "push", "push", "push"], [[["ab", "b", "cab"]], ["a"], ["b"], ["c"], ["b"]]], "After 'ab' the keywords 'ab' and 'b' both end here (2); after 'c' nothing ends (0); after 'cb' only 'b' (1). Output: null,0,2,0,1."),
        ],
        hidden=_tally_cases,
        time_limit_ms=3000,
        reference='''
from collections import deque
class KeywordTally:
    def __init__(self, words: List[str]):
        self.nxt = [{}]
        self.cnt = [0]
        for w in words:
            s = 0
            for ch in w:
                t = self.nxt[s].get(ch)
                if t is None:
                    t = len(self.nxt)
                    self.nxt.append({})
                    self.cnt.append(0)
                    self.nxt[s][ch] = t
                s = t
            self.cnt[s] += 1
        self.fail = [0] * len(self.nxt)
        q = deque()
        for ch, v in self.nxt[0].items():
            q.append(v)
        while q:
            u = q.popleft()
            self.cnt[u] += self.cnt[self.fail[u]]
            for ch, v in self.nxt[u].items():
                f = self.fail[u]
                while f and ch not in self.nxt[f]:
                    f = self.fail[f]
                self.fail[v] = self.nxt[f].get(ch, 0)
                q.append(v)
        self.state = 0

    def push(self, letter: str) -> int:
        s = self.state
        nxt = self.nxt
        while s and letter not in nxt[s]:
            s = self.fail[s]
        s = nxt[s].get(letter, 0)
        self.state = s
        return self.cnt[s]
''',
    ),
]
