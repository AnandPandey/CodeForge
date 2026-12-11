"""
CodeForge originals: binary search (arrays / answer search) and linked lists.
"""
from cf import problem, fn


# ---------------------------------------------------------------------------
# generators
# ---------------------------------------------------------------------------
def _bands_case(rng, n, q, lo, hi):
    nums = sorted(rng.randint(lo, hi) for _ in range(n))
    bands = []
    for _ in range(q):
        a, b = rng.randint(lo - 5, hi + 5), rng.randint(lo - 5, hi + 5)
        bands.append([min(a, b), max(a, b)])
    return [nums, bands]


def _bands_cases(rng):
    return [
        [[7], [[7, 7], [8, 9], [-3, 6]]],
        [[-5, -5, -5, 0, 0, 2], [[-5, -5], [-6, 0], [1, 1], [-100, 100]]],
        _bands_case(rng, 30, 30, -20, 20),
        _bands_case(rng, 1000, 1000, -50, 50),
        _bands_case(rng, 100000, 100000, -10**9, 10**9),
        _bands_case(rng, 100000, 100000, 0, 100),
        [[3] * 100000, [[3, 3]] * 50000 + [[4, 9]] * 50000],
    ]


def _donation_case(rng, n, q, hi, zero_prob=0.3):
    d = [0 if rng.random() < zero_prob else rng.randint(1, hi) for _ in range(n)]
    total = sum(d)
    goals = [rng.randint(1, max(1, total + total // 10 + 1)) for _ in range(q)]
    return [d, goals]


def _donation_cases(rng):
    return [
        [[0], [1]],
        [[0, 0, 0], [1, 5]],
        [[4], [1, 4, 5]],
        _donation_case(rng, 40, 40, 20),
        _donation_case(rng, 1000, 1000, 1000),
        _donation_case(rng, 100000, 100000, 10000),
        _donation_case(rng, 100000, 100000, 1, 0.9),
    ]


def _ring_case(rng, length, m, q):
    return [length, [rng.randrange(length) for _ in range(m)], [rng.randrange(length) for _ in range(q)]]


def _ring_cases(rng):
    return [
        [1, [0], [0]],
        [5, [0], [3, 0, 1, 4]],
        [10, [9, 9, 2], [0, 1, 5, 6, 9]],
        _ring_case(rng, 100, 5, 60),
        _ring_case(rng, 10**9, 3, 1000),
        _ring_case(rng, 10**9, 100000, 100000),
        _ring_case(rng, 10**9, 1, 100000),
        _ring_case(rng, 1000, 100000, 100000),
    ]


def _sprinkler_case(rng, n, hi, k, cluster=False):
    if cluster:
        centers = [rng.randint(0, hi) for _ in range(max(1, k))]
        p = [min(hi, max(0, rng.choice(centers) + rng.randint(-1000, 1000))) for _ in range(n)]
    else:
        p = [rng.randint(0, hi) for _ in range(n)]
    return [p, k]


def _sprinkler_cases(rng):
    return [
        [[0], 1],
        [[5, 5, 5], 1],
        [[0, 10], 1],
        [[0, 10], 2],
        [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 2],
        _sprinkler_case(rng, 50, 100, 4),
        _sprinkler_case(rng, 1000, 10**9, 17),
        _sprinkler_case(rng, 100000, 10**9, 1),
        _sprinkler_case(rng, 100000, 10**9, 50000),
        _sprinkler_case(rng, 100000, 10**9, 300, cluster=True),
        _sprinkler_case(rng, 100000, 10**9, 99999),
    ]


def _flood_case(rng, n, hi, budget):
    return [[rng.randint(0, hi) for _ in range(n)], budget]


def _flood_cases(rng):
    return [
        [[5], 0],
        [[5], 1000],
        [[3, 3, 3], 2],
        [[0, 10], 4],
        _flood_case(rng, 40, 100, 700),
        _flood_case(rng, 1000, 1000, 5 * 10**5),
        _flood_case(rng, 100000, 10**8, 10**9),
        _flood_case(rng, 100000, 10**8, 0),
        _flood_case(rng, 100000, 100, 10**9),
        [[10**8], 10**9],
    ]


def _cross_case(rng, n, m, hi, k=None):
    a = [rng.randint(0, hi) for _ in range(n)]
    b = [rng.randint(0, hi) for _ in range(m)]
    return [a, b, k if k is not None else rng.randint(1, n * m)]


def _cross_cases(rng):
    return [
        [[4], [4], 1],
        [[0, 0], [5, 5], 4],
        [[1, 2, 3], [1, 2, 3], 1],
        [[1, 2, 3], [1, 2, 3], 9],
        _cross_case(rng, 10, 12, 30),
        _cross_case(rng, 500, 400, 1000),
        _cross_case(rng, 20000, 20000, 10**6),
        _cross_case(rng, 20000, 20000, 10**6, 20000 * 20000),
        _cross_case(rng, 20000, 20000, 10**6, 1),
        _cross_case(rng, 20000, 20000, 50),
        _cross_case(rng, 20000, 15000, 10**6, 20000 * 15000 // 2),
    ]


def _vals(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def _peak_cases(rng):
    return [
        [[]],
        [[5]],
        [[1, 2]],
        [[1, 3, 1]],
        [[2, 2, 2, 2]],
        [[1, 2, 3, 4, 5]],
        [_vals(rng, 30, 0, 9)],
        [_vals(rng, 1000, -100, 100)],
        [_vals(rng, 50000, -10**9, 10**9)],
        [[(i % 2) * 5 for i in range(50000)]],
    ]


def _halves_cases(rng):
    return [
        [[]],
        [[9]],
        [[1, 2]],
        [[1, 2, 3]],
        [_vals(rng, 10, 0, 99)],
        [_vals(rng, 11, 0, 99)],
        [_vals(rng, 1000, -10**9, 10**9)],
        [_vals(rng, 50000, -10**9, 10**9)],
        [_vals(rng, 49999, -10**9, 10**9)],
    ]


def _weave_cases(rng):
    return [
        [[], [], 1],
        [[1, 2, 3], [], 2],
        [[], [4, 5], 3],
        [[1], [2], 1],
        [[1, 2, 3, 4, 5, 6], [7, 8, 9], 10],
        [_vals(rng, 20, 0, 9), _vals(rng, 7, 0, 9), 3],
        [_vals(rng, 1000, -100, 100), _vals(rng, 1500, -100, 100), 7],
        [_vals(rng, 50000, -10**9, 10**9), _vals(rng, 50000, -10**9, 10**9), 1],
        [_vals(rng, 50000, -10**9, 10**9), _vals(rng, 20000, -10**9, 10**9), 123],
        [_vals(rng, 30000, 0, 9), _vals(rng, 30000, 0, 9), 50000],
    ]


def _fold_cases(rng):
    return [
        [[]],
        [[7]],
        [[1, 2]],
        [[1, 2, 3]],
        [_vals(rng, 10, -9, 9)],
        [_vals(rng, 11, -9, 9)],
        [_vals(rng, 1000, -10**8, 10**8)],
        [_vals(rng, 50000, -10**8, 10**8)],
        [_vals(rng, 49999, -10**8, 10**8)],
    ]


def _regroup_cases(rng):
    return [
        [[]],
        [[4]],
        [[3, 3, 3]],
        [[1, 2, 3, 4]],
        [_vals(rng, 20, 0, 4)],
        [_vals(rng, 1000, -10, 10)],
        [_vals(rng, 50000, -1000, 1000)],
        [_vals(rng, 50000, 0, 3)],
        [_vals(rng, 50000, -10**9, 10**9)],
    ]


PROBLEMS = [
    # ------------------------------------------------------------------ binary search
    problem(
        slug="sorted-band-counts",
        title="Sorted Band Counts",
        difficulty="EASY",
        topics=["binary-search"],
        tags=["bisect", "counting"],
        statement="""
A weather station logged a sorted list of readings `nums` (non-decreasing). An analyst asks many questions of the form "how many readings fall inside the band `[low, high]`, both ends included?".

For every band in `bands`, return how many entries of `nums` lie in that band. Answers must be returned in the same order as the bands.
""",
        constraints="- `1 <= nums.length, bands.length <= 10^5`\n- `-10^9 <= nums[i] <= 10^9`, and `nums` is sorted in non-decreasing order\n- `bands[i] = [low, high]` with `-10^9 - 5 <= low <= high <= 10^9 + 5`",
        hints=["Scanning the whole array for each band is far too slow with 10^5 bands.", "The number of values `<= x` is a boundary position you can locate by halving the search range.", "Answer = (count of values `<= high`) - (count of values `< low`)."],
        editorial="Because `nums` is sorted, the count of values below `low` is the leftmost insertion index of `low`, and the count of values at most `high` is the rightmost insertion index of `high`. Their difference is the answer. Two binary searches per band give O((n + q) log n) overall.",
        signature=fn("countInBands", [("nums", "int[]"), ("bands", "int[][]")], "int[]"),
        samples=[
            ([[1, 3, 3, 5, 8, 13], [[3, 5], [4, 4], [0, 100]]], "Band [3,5] holds 3, 3 and 5; band [4,4] holds nothing; the last band holds all six."),
        ],
        hidden=_bands_cases,
        reference='''
from bisect import bisect_left, bisect_right
class Solution:
    def countInBands(self, nums: List[int], bands: List[List[int]]) -> List[int]:
        return [bisect_right(nums, hi) - bisect_left(nums, lo) for lo, hi in bands]
''',
    ),
    problem(
        slug="donation-goal-day",
        title="Donation Goal Day",
        difficulty="EASY",
        topics=["binary-search"],
        tags=["prefix-sum", "bisect"],
        statement="""
A charity records the amount received on each day: `donations[i]` is the total for day `i + 1` (a quiet day can be `0`). Supporters ask, for various target totals, on which day the running total first reaches that target.

For each goal in `goals`, return the 1-based number of the first day on which the cumulative donations are at least the goal, or `-1` if the goal is never reached.
""",
        constraints="- `1 <= donations.length, goals.length <= 10^5`\n- `0 <= donations[i] <= 10^4`\n- `1 <= goals[j] <= 10^9`",
        hints=["Build the running totals once; they never decrease.", "For each goal you want the first position where the running total is `>=` the goal."],
        editorial="Cumulative sums are non-decreasing, so the first index whose prefix total is at least the goal can be found with a lower-bound binary search. If it lands past the end, the goal is unreachable. O((n + q) log n).",
        signature=fn("firstDayReaching", [("donations", "int[]"), ("goals", "int[]")], "int[]"),
        samples=[
            ([[5, 0, 10, 2, 8], [5, 15, 25, 26]], "Running totals are 5, 5, 15, 17, 25, so the goals are reached on days 1, 3, 5 and never."),
        ],
        hidden=_donation_cases,
        reference='''
from bisect import bisect_left
from itertools import accumulate
class Solution:
    def firstDayReaching(self, donations: List[int], goals: List[int]) -> List[int]:
        pre = list(accumulate(donations))
        out = []
        for g in goals:
            i = bisect_left(pre, g)
            out.append(i + 1 if i < len(pre) else -1)
        return out
''',
    ),
    problem(
        slug="ring-road-nearest-stop",
        title="Ring Road Nearest Stop",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["circular", "sorting"],
        statement="""
A circular road has length `length`. Positions are integers in `[0, length)`, and travelling between two positions can go either way around the ring, so the distance between `a` and `b` is `min(|a - b|, length - |a - b|)`.

`stops` lists the positions of bus stops (unsorted, duplicates allowed, at least one). For every position in `homes`, return the distance to the nearest stop. Results must follow the order of `homes`.
""",
        constraints="- `1 <= length <= 10^9`\n- `1 <= stops.length, homes.length <= 10^5`\n- `0 <= stops[i], homes[j] < length`",
        hints=["Sort the stops once.", "On a ring, the nearest stop is either the first stop at or after the home or the last stop before it, wrapping around the ends.", "Don't forget that the straight-line difference may be longer than going the other way round."],
        editorial="Sort stops. For a home h, the insertion index i gives the successor `stops[i % m]` and predecessor `stops[(i - 1) % m]` (wrapping around the ring). Evaluate the circular distance to both and take the smaller. O((m + q) log m).",
        signature=fn("nearestStopDistances", [("length", "int"), ("stops", "int[]"), ("homes", "int[]")], "int[]"),
        samples=[
            ([12, [1, 6], [11, 4, 9]], "Home 11 is 2 steps from stop 1 across the wrap; home 4 is 2 from stop 6; home 9 is 3 from stop 6."),
            ([5, [0], [3]], "Going forward costs 3, going backward costs 2."),
        ],
        hidden=_ring_cases,
        reference='''
from bisect import bisect_left
class Solution:
    def nearestStopDistances(self, length: int, stops: List[int], homes: List[int]) -> List[int]:
        s = sorted(stops)
        m = len(s)
        out = []
        for h in homes:
            i = bisect_left(s, h)
            best = length
            for c in (s[i % m], s[(i - 1) % m]):
                d = abs(c - h)
                d = min(d, length - d)
                if d < best:
                    best = d
            out.append(best)
        return out
''',
    ),
    problem(
        slug="sprinkler-min-radius",
        title="Sprinkler Minimum Radius",
        difficulty="MEDIUM",
        topics=["binary-search", "greedy"],
        tags=["binary-search-on-answer", "coverage"],
        statement="""
Plants stand along a straight garden path at the integer positions in `plants` (unsorted, duplicates allowed). You will install exactly `k` identical sprinklers anywhere along the path (not necessarily at integer spots). A sprinkler with integer radius `r` waters every point within distance `r` of it.

Return the smallest integer `r` such that the `k` sprinklers can be placed so that every plant gets water.
""",
        constraints="- `1 <= plants.length <= 10^5`\n- `0 <= plants[i] <= 10^9`\n- `1 <= k <= plants.length`",
        hints=["If radius `r` works, every larger radius works too.", "To test a radius greedily: take the leftmost unwatered plant and let a sprinkler cover from that plant to `plant + 2r`.", "Binary search the radius between 0 and the garden width."],
        editorial="Feasibility is monotone in r. Check a radius by sorting the plants and repeatedly covering the leftmost uncovered plant with a segment of length 2r, counting segments; feasible if at most k are needed. Binary search r in [0, max - min]. O(n log n + k log n log W) using bisect to jump over covered plants.",
        signature=fn("minRadius", [("plants", "int[]"), ("k", "int")], "int"),
        samples=[
            ([[1, 2, 9, 10, 11, 20], 3], "With r = 1 the groups {1,2}, {9,10,11} and {20} each fit a sprinkler; r = 0 would need 6."),
            ([[0, 10], 1], "One sprinkler in the middle at position 5 with radius 5."),
        ],
        hidden=_sprinkler_cases,
        reference='''
from bisect import bisect_right
class Solution:
    def minRadius(self, plants: List[int], k: int) -> int:
        p = sorted(plants)
        n = len(p)
        def ok(r):
            i = 0
            used = 0
            while i < n:
                used += 1
                if used > k:
                    return False
                i = bisect_right(p, p[i] + 2 * r, i)
            return True
        lo, hi = 0, p[-1] - p[0]
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
''',
    ),
    problem(
        slug="reservoir-fill-level",
        title="Reservoir Fill Level",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search-on-answer"],
        statement="""
A row of empty basins sits side by side, and `heights[i]` is the floor height of basin `i`. Pouring water raises the shared water surface to a level `L`. A basin whose floor is below `L` holds `L - heights[i]` units of water; basins with floors at or above `L` hold none.

You have `budget` units of water in total. Return the highest integer level `L` such that the total water needed does not exceed `budget`.
""",
        constraints="- `1 <= heights.length <= 10^5`\n- `0 <= heights[i] <= 10^8`\n- `0 <= budget <= 10^9`",
        hints=["The total water needed grows as the level rises.", "Try binary searching the level and summing the needed water for each candidate.", "The lowest floor is always a valid level (it needs 0 water)."],
        editorial="needed(L) = sum(max(0, L - h)) is non-decreasing in L. Binary search the largest L in [min(h), min(h) + budget] with needed(L) <= budget. O(n log budget).",
        signature=fn("maxLevel", [("heights", "int[]"), ("budget", "int")], "int"),
        samples=[
            ([[4, 1, 3], 5], "Level 4 needs 0 + 3 + 1 = 4 units; level 5 would need 7."),
            ([[2, 2], 0], "No water at all: only the floor level 2 works."),
        ],
        hidden=_flood_cases,
        reference='''
class Solution:
    def maxLevel(self, heights: List[int], budget: int) -> int:
        lo = min(heights)
        hi = lo + budget
        while lo < hi:
            mid = (lo + hi + 1) // 2
            need = 0
            for h in heights:
                if h < mid:
                    need += mid - h
            if need <= budget:
                lo = mid
            else:
                hi = mid - 1
        return lo
''',
    ),
    problem(
        slug="kth-cross-gap",
        title="Kth Smallest Cross Gap",
        difficulty="HARD",
        topics=["binary-search"],
        tags=["binary-search-on-answer", "two-pointers", "sorting"],
        statement="""
Two sensor arrays, `a` and `b`, each hold integer readings (unsorted, duplicates allowed). Consider all `a.length * b.length` cross gaps `|a[i] - b[j]|`, one for every pair with `i` from `a` and `j` from `b`.

Return the `k`-th smallest cross gap, counting from 1 and counting equal gaps separately. For example, if the gaps are 0, 0, 3 then the 2nd smallest is 0.
""",
        constraints="- `1 <= a.length, b.length <= 20000`\n- `0 <= a[i], b[j] <= 10^6`\n- `1 <= k <= a.length * b.length`",
        hints=["Listing all gaps takes up to 4 * 10^8 entries; avoid it.", "Instead ask: how many pairs have gap at most `d`? That count only grows with `d`.", "After sorting `b`, the count for one value `x` of `a` is the number of `b` entries inside `[x - d, x + d]`."],
        editorial="Sort b. For a candidate gap d, count pairs with |a_i - b_j| <= d as sum over a_i of (upper(a_i + d) - lower(a_i - d)) in b. The count is monotone in d, so binary search the smallest d in [0, 10^6] whose count is at least k. O((n log m) log W).",
        signature=fn("kthCrossGap", [("a", "int[]"), ("b", "int[]"), ("k", "int")], "int"),
        samples=[
            ([[1, 5], [2, 9], 3], "The gaps are 1, 8, 3, 4; sorted: 1, 3, 4, 8, so the third is 4."),
            ([[2, 2], [2, 7], 2], "The gaps are 0, 5, 0, 5; the second smallest is 0."),
        ],
        hidden=_cross_cases,
        time_limit_ms=4000,
        reference='''
from bisect import bisect_left, bisect_right
class Solution:
    def kthCrossGap(self, a: List[int], b: List[int], k: int) -> int:
        b = sorted(b)
        lo, hi = 0, 10**6
        while lo < hi:
            mid = (lo + hi) // 2
            cnt = 0
            for x in a:
                cnt += bisect_right(b, x + mid) - bisect_left(b, x - mid)
            if cnt >= k:
                hi = mid
            else:
                lo = mid + 1
        return lo
''',
    ),
    # ------------------------------------------------------------------ linked lists
    problem(
        slug="peak-values-list",
        title="Peak Values List",
        difficulty="EASY",
        topics=["linked-list"],
        tags=["traversal"],
        statement="""
Given the head of a singly linked list, build and return a new list that contains, in the original order, the values of every **peak** node. A node is a peak if it has both a previous and a next node and its value is strictly greater than both of their values. The first and last nodes are never peaks.

If there are no peaks, return an empty list.
""",
        constraints="- `0 <= number of nodes <= 5 * 10^4`\n- `-10^9 <= Node.val <= 10^9`",
        hints=["Keep track of the previous value while walking along the list.", "Look one node ahead before deciding whether the current node is a peak."],
        editorial="Walk the list with a previous pointer; for each interior node compare its value with the previous and next values, and append a new node to the result when it is larger than both. O(n) time.",
        signature=fn("keepPeaks", [("head", "ListNode")], "ListNode"),
        samples=[
            ([[1, 3, 2, 2, 5, 4, 6]], "3 beats 1 and 2; 5 beats 2 and 4; the final 6 has no next node."),
            ([[1, 2, 3]], "Nothing is higher than both neighbours."),
        ],
        hidden=_peak_cases,
        reference='''
class Solution:
    def keepPeaks(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode(0)
        prev = None
        cur = head
        while cur and cur.next:
            if prev is not None and cur.val > prev.val and cur.val > cur.next.val:
                tail.next = ListNode(cur.val)
                tail = tail.next
            prev = cur
            cur = cur.next
        return dummy.next
''',
    ),
    problem(
        slug="swap-list-halves",
        title="Swap List Halves",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["two-pointers", "in-place"],
        statement="""
A list of `n` nodes is split into a front half (the first `n // 2` nodes), a back half (the last `n // 2` nodes), and, when `n` is odd, a single middle node.

Rearrange the list so that it reads: back half, then the middle node (if any), then the front half. Within each part the order of nodes stays the same. Return the new head.
""",
        constraints="- `0 <= number of nodes <= 5 * 10^4`\n- `-10^9 <= Node.val <= 10^9`",
        hints=["Find the middle with a slow and a fast pointer.", "You need to cut the list in two places and reconnect the three pieces in a different order."],
        editorial="Find the length, then the end of the front half and the start of the back half. Detach the pieces, link back -> middle -> front, and terminate the new tail. O(n) time, O(1) extra space.",
        signature=fn("swapHalves", [("head", "ListNode")], "ListNode"),
        samples=[
            ([[1, 2, 3, 4, 5]], "Front [1,2], middle 3, back [4,5] become [4,5], 3, [1,2]."),
            ([[1, 2, 3, 4]], "Even length: [3,4] then [1,2]."),
        ],
        hidden=_halves_cases,
        reference='''
class Solution:
    def swapHalves(self, head: Optional[ListNode]) -> Optional[ListNode]:
        n = 0
        cur = head
        while cur:
            n += 1
            cur = cur.next
        h = n // 2
        if h == 0:
            return head
        front_end = head
        for _ in range(h - 1):
            front_end = front_end.next
        mid = None
        back = front_end.next
        if n % 2 == 1:
            mid = back
            back = mid.next
            mid.next = None
        front_end.next = None
        tail = back
        while tail.next:
            tail = tail.next
        if mid:
            tail.next = mid
            mid.next = head
        else:
            tail.next = head
        return back
''',
    ),
    problem(
        slug="block-interleave-lists",
        title="Block Interleave Lists",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["merge", "pointers"],
        statement="""
Merge two linked lists by taking turns in blocks. Starting with `first`, take up to `k` nodes from it, then up to `k` nodes from `second`, then up to `k` from `first` again, and so on, always continuing where each list left off. When one list runs out, the remaining nodes of the other list are appended in order.

Return the head of the merged list.
""",
        constraints="- `0 <= length of each list <= 5 * 10^4`\n- `1 <= k <= 10^5`\n- `-10^9 <= Node.val <= 10^9`",
        hints=["Use a dummy head and a tail pointer.", "A small inner loop that moves up to `k` nodes from one list at a time keeps the code simple.", "Stop when both lists are empty; an empty list just gets skipped."],
        editorial="Alternate between the two lists; on each turn relink up to k nodes onto the tail and advance. Loop until both are exhausted. O(n + m).",
        signature=fn("interleaveBlocks", [("first", "ListNode"), ("second", "ListNode"), ("k", "int")], "ListNode"),
        samples=[
            ([[1, 2, 3, 4, 5], [10, 20, 30], 2], "1,2 then 10,20 then 3,4 then 30 (only one left) then 5."),
            ([[], [4, 5], 3], "The first list is empty, so the second one is returned."),
        ],
        hidden=_weave_cases,
        reference='''
class Solution:
    def interleaveBlocks(self, first: Optional[ListNode], second: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = tail = ListNode(0)
        a, b = first, second
        turn_a = True
        while a or b:
            src = a if turn_a else b
            cnt = 0
            while src and cnt < k:
                nxt = src.next
                tail.next = src
                tail = src
                src = nxt
                cnt += 1
            if turn_a:
                a = src
            else:
                b = src
            turn_a = not turn_a
        tail.next = None
        return dummy.next
''',
    ),
    problem(
        slug="mirror-fold-sums",
        title="Mirror Fold Sums",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["two-pointers", "reverse"],
        statement="""
Fold a list in half like a sheet of paper, so that the first node lands on the last, the second on the second-to-last, and so on. Return a new list whose nodes hold the sum of each pair of stacked values, from the outside in. If the list has an odd length, the middle node is alone and keeps its own value.

For a list of `n` nodes the result has `ceil(n / 2)` nodes.
""",
        constraints="- `0 <= number of nodes <= 5 * 10^4`\n- `-10^8 <= Node.val <= 10^8`",
        hints=["Pairing the first node with the last is hard going forward only; reverse the second half.", "Find the middle with slow/fast pointers, reverse from there, then walk both halves together."],
        editorial="Locate the middle with fast/slow pointers, reverse the second half (or copy it to a stack), and walk the two halves together emitting sums. The middle element of an odd list is emitted by itself. O(n).",
        signature=fn("foldSums", [("head", "ListNode")], "ListNode"),
        samples=[
            ([[1, 2, 3, 4, 5]], "1+5, 2+4, and 3 alone: [6, 6, 3]."),
            ([[4, 1, 1, 4]], "4+4 and 1+1."),
        ],
        hidden=_fold_cases,
        reference='''
class Solution:
    def foldSums(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        cur = head
        while cur:
            vals.append(cur.val)
            cur = cur.next
        n = len(vals)
        dummy = tail = ListNode(0)
        i, j = 0, n - 1
        while i <= j:
            v = vals[i] if i == j else vals[i] + vals[j]
            tail.next = ListNode(v)
            tail = tail.next
            i += 1
            j -= 1
        return dummy.next
''',
    ),
    problem(
        slug="frequency-regroup-list",
        title="Frequency Regroup List",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["hash-map", "stable-grouping"],
        statement="""
Regroup the nodes of a list so that all nodes with the same value sit together. The groups are ordered by how many nodes they contain, largest group first. Two groups of equal size are ordered by which value appeared first in the original list.

Return the head of the regrouped list.
""",
        constraints="- `0 <= number of nodes <= 5 * 10^4`\n- `-10^9 <= Node.val <= 10^9`",
        hints=["Count each value and remember the position where it first occurred.", "Sort the distinct values by `(-count, first_position)` and then emit each value `count` times."],
        editorial="One pass records the count and first-appearance index of each value. Sort the distinct values by (-count, first index) and rebuild the list, writing each value count times. O(n + d log d) for d distinct values.",
        signature=fn("regroupByFrequency", [("head", "ListNode")], "ListNode"),
        samples=[
            ([[4, 7, 4, 9, 7, 4]], "4 appears 3 times, 7 twice, 9 once."),
            ([[5, 6, 5, 6, 7]], "5 and 6 both appear twice; 5 came first."),
        ],
        hidden=_regroup_cases,
        reference='''
class Solution:
    def regroupByFrequency(self, head: Optional[ListNode]) -> Optional[ListNode]:
        cnt = {}
        first = {}
        i = 0
        cur = head
        while cur:
            if cur.val not in cnt:
                cnt[cur.val] = 0
                first[cur.val] = i
            cnt[cur.val] += 1
            i += 1
            cur = cur.next
        dummy = tail = ListNode(0)
        for v in sorted(cnt, key=lambda x: (-cnt[x], first[x])):
            for _ in range(cnt[v]):
                tail.next = ListNode(v)
                tail = tail.next
        return dummy.next
''',
    ),
]
