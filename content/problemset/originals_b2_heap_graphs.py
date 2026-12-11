"""
CodeForge originals, batch 2: heap, backtracking, graphs and advanced graphs.
"""
from cf import problem, fn, cls


# ---------------------------------------------------------------------------
# generators
# ---------------------------------------------------------------------------
def _conn_edges(rng, n, extra, lo=None, hi=None, loops=False):
    """Connected undirected multigraph edge list (weights if lo/hi given), labels shuffled."""
    perm = list(range(n))
    rng.shuffle(perm)
    edges = []
    for i in range(1, n):
        edges.append((perm[i], perm[rng.randrange(i)]))
    for _ in range(extra):
        a, b = rng.randrange(n), rng.randrange(n)
        if a == b and not loops:
            if n == 1:
                break
            b = (a + 1 + rng.randrange(n - 1)) % n
        edges.append((a, b))
    out = []
    for a, b in edges:
        if rng.random() < 0.5:
            a, b = b, a
        out.append([a, b] if lo is None else [a, b, rng.randint(lo, hi)])
    rng.shuffle(out)
    return out


def _rand_edges(rng, n, m, loops=False):
    out = []
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a == b and not loops and n > 1:
            b = (a + 1 + rng.randrange(n - 1)) % n
        out.append([a, b])
    return out


# ---------------------------------------------------------------------------
# HEAP
# ---------------------------------------------------------------------------
def _mode_ops(rng, count, pool, p_push, p_evict):
    ops = ["ModeBoard"]
    args = [[]]
    for _ in range(count):
        r = rng.random()
        if r < p_push:
            ops.append("push")
            args.append([rng.choice(pool)])
        elif r < p_push + p_evict:
            ops.append("evict")
            args.append([])
        else:
            ops.append("mode")
            args.append([])
    return [ops, args]


def _listings(rng, n, days, maxprice, span):
    out = []
    for _ in range(n):
        o = rng.randint(0, days)
        out.append([rng.randint(1, maxprice), o, o + rng.randint(0, span)])
    rng.shuffle(out)
    return out


def _visits(rng, k, days):
    return sorted(rng.randint(0, days) for _ in range(k))


def _hop_case(rng, n, m, k, connected=True):
    if connected:
        edges = _conn_edges(rng, n, max(0, m - (n - 1)))
    else:
        edges = _rand_edges(rng, n, m)
    return [n, edges, rng.randrange(n), k]


def _path_edges(rng, n):
    perm = list(range(n))
    rng.shuffle(perm)
    return [[perm[i], perm[i + 1]] for i in range(n - 1)], perm


def _ferries(rng, n, m, maxt, maxp, backbone=True):
    out = []
    if backbone:
        perm = list(range(1, n - 1))
        rng.shuffle(perm)
        chain = [0] + perm + [n - 1] if n > 1 else [0]
        for a, b in zip(chain, chain[1:]):
            out.append([a, b, rng.randint(1, maxt), rng.randint(1, maxp)])
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        out.append([a, b, rng.randint(1, maxt), rng.randint(1, maxp)])
    rng.shuffle(out)
    return [n, out]


def _cut_case(rng, n, m, forest_like=False):
    if forest_like:
        links = _conn_edges(rng, n, 0)
        links += _rand_edges(rng, n, max(0, m - len(links)), loops=True)
        rng.shuffle(links)
    else:
        links = _rand_edges(rng, n, m, loops=True)
    order = list(range(len(links)))
    rng.shuffle(order)
    return [n, links, order]


def _outage_case(rng, n, extra, lo, hi):
    return [n, _conn_edges(rng, n, extra, lo, hi)]


PROBLEMS = [
    problem(
        slug="rain-barrel-balancer",
        title="Rain Barrel Balancer",
        difficulty="EASY",
        topics=["heap"],
        tags=["heap", "simulation"],
        statement="""
A farm has `barrels` empty rain barrels numbered `0..barrels-1`. A storm delivers a series of downpours, `rains[0], rains[1], ...`, in this order. Each downpour is collected entirely by **one** barrel: the barrel that currently holds the **least water**. If several barrels are tied for the least water, the one with the **smallest number** is used.

Return the final amount of water in every barrel, as an array of length `barrels` (index = barrel number).
""",
        constraints="- `1 <= barrels <= 10^5`\n- `0 <= rains.length <= 10^5`\n- `1 <= rains[i] <= 10^4`",
        hints=["You repeatedly need the barrel with the smallest `(water, number)` pair and then change that barrel's water.", "Keep `(water, number)` pairs in a min-heap; pop the best barrel, add the rain, push it back."],
        editorial="Store `(water, barrel)` in a min-heap, which orders by water first and by barrel number second, exactly the tie-break required. For each downpour pop the top, add the rain and push the updated pair back; this costs `O(log barrels)`. After the storm read the levels out of the heap. Scanning all barrels for every downpour is `O(barrels * rains)`, about `10^10` steps at the limits.",
        signature=fn("barrelLevels", [("barrels", "int"), ("rains", "int[]")], "int[]"),
        samples=[
            ([3, [5, 2, 4, 1]], "5 goes to barrel 0; 2 to barrel 1; 4 to barrel 2; barrel 1 (water 2) is now the lowest and gets the 1. Result [5, 3, 4]."),
            ([2, []], "No rain, both barrels stay empty."),
        ],
        hidden=lambda rng: [
            [1, []],
            [1, [7, 3, 9]],
            [4, [1, 1, 1, 1, 1, 1]],
            [5, [3]],
            [3, [10, 10, 10, 10, 10, 10, 10]],
            [6, [rng.randint(1, 20) for _ in range(40)]],
            [100, [rng.randint(1, 10**4) for _ in range(1000)]],
            [100000, [rng.randint(1, 10**4) for _ in range(100000)]],
            [50000, [10**4] * 100000],
            [30000, [rng.randint(1, 3) for _ in range(100000)]],
        ],
        reference='''
class Solution:
    def barrelLevels(self, barrels: int, rains: List[int]) -> List[int]:
        h = [(0, i) for i in range(barrels)]
        heapq.heapify(h)
        for r in rains:
            w, i = h[0]
            heapq.heapreplace(h, (w + r, i))
        out = [0] * barrels
        for w, i in h:
            out[i] = w
        return out
''',
    ),
    problem(
        slug="ticket-resale-visits",
        title="Ticket Resale Visits",
        difficulty="MEDIUM",
        topics=["heap"],
        tags=["heap", "sweep", "scheduling"],
        statement="""
A resale board lists tickets. Each listing is `[price, openDay, lastDay]`: it appears on the board at the start of day `openDay`, stays available through day `lastDay` (inclusive) and is then removed. A listing can be bought only once.

You visit the board on the days given in `visits`, in non-decreasing order (several visits may fall on the same day, and they are handled in the given order). At each visit you buy the **cheapest** listing that is available on that day. If several available listings cost the same, buy the one with the **earliest `lastDay`**. If nothing is available, you buy nothing.

Return an array with the price paid at each visit, or `-1` for a visit where nothing could be bought.
""",
        constraints="- `0 <= listings.length <= 5 * 10^4`\n- `0 <= visits.length <= 5 * 10^4`\n- `1 <= price <= 10^6`, `0 <= openDay <= lastDay <= 10^6`\n- `0 <= visits[i] <= 10^6`, and `visits` is sorted in non-decreasing order",
        hints=["Process the visits in time order and bring listings onto the board as their `openDay` arrives.", "Among listings on the board you only ever need the best one: a heap keyed by `(price, lastDay)`.", "Expired listings can be thrown away lazily, whenever they reach the top of the heap."],
        editorial="Sort the listings by `openDay`. For each visit day, push every listing with `openDay <= day` into a min-heap keyed by `(price, lastDay)`. Then pop expired entries (`lastDay < day`) from the top; because visit days never decrease, an expired listing can never become valid again, so dropping it when it surfaces is safe. If the heap is not empty, pop it and report the price, otherwise report `-1`. Total cost `O((L + V) log L)`; rescanning all listings for each visit is `O(L * V)`.",
        signature=fn("resalePrices", [("listings", "int[][]"), ("visits", "int[]")], "int[]"),
        samples=[
            ([[[30, 0, 5], [20, 2, 2], [25, 1, 9]], [0, 2, 2, 3]],
             "Day 0: only the 30 ticket is listed, buy it. Day 2: 20 and 25 are both available, buy 20; the second visit that day buys 25. Day 3: nothing is left."),
            ([[[10, 4, 6]], [1, 3]], "The listing opens on day 4, after both visits."),
        ],
        hidden=lambda rng: [
            [[], []],
            [[], [1, 2, 3]],
            [[[5, 0, 0]], []],
            [[[7, 3, 3], [7, 3, 8], [7, 0, 9]], [3, 3, 3, 3]],
            [[[4, 0, 100]], [0, 0, 0]],
            [_listings(rng, 30, 20, 10, 6), _visits(rng, 25, 25)],
            [_listings(rng, 2000, 500, 50, 40), _visits(rng, 1500, 540)],
            [_listings(rng, 50000, 10**6, 10**6, 100), _visits(rng, 50000, 10**6)],
            [_listings(rng, 50000, 1000, 1000, 10**6 - 1000), _visits(rng, 50000, 1000)],
            [_listings(rng, 50000, 10**6, 5, 10**6), _visits(rng, 50000, 10**6)],
        ],
        reference='''
class Solution:
    def resalePrices(self, listings: List[List[int]], visits: List[int]) -> List[int]:
        items = sorted(listings, key=lambda x: x[1])
        h = []
        p = 0
        out = []
        for d in visits:
            while p < len(items) and items[p][1] <= d:
                heapq.heappush(h, (items[p][0], items[p][2]))
                p += 1
            while h and h[0][1] < d:
                heapq.heappop(h)
            out.append(heapq.heappop(h)[0] if h else -1)
        return out
''',
    ),
    problem(
        slug="sliding-mode-board",
        title="Sliding Mode Board",
        difficulty="MEDIUM",
        topics=["heap"],
        tags=["heap", "design", "lazy-deletion", "queue"],
        statement="""
A display board shows the most recent readings of a sensor in a queue. Implement the class `ModeBoard`:

- `ModeBoard()` creates an empty board.
- `push(value)` adds a reading to the **back** of the queue.
- `evict()` removes the reading at the **front** (the oldest one) and returns it, or returns `-1` if the board is empty.
- `mode()` returns the value that currently appears **most often** on the board. If several values tie, return the **smallest** of them. Returns `-1` if the board is empty.

Tests list the operations and their arguments; the expected output lists each operation's result (`null` for the constructor and `push`).
""",
        constraints="- At most `10^5` operations in total.\n- `1 <= value <= 10^9`",
        hints=["A queue answers `evict`, a hash map keeps the counts. The hard part is `mode`.", "Push `(-count, value)` into a heap every time a count changes, even though old entries become stale.", "When you ask for the mode, discard heap tops whose stored count no longer matches the real count."],
        editorial="Keep a deque of readings, a dict of counts and a max-heap of `(-count, value)` entries. Every `push` or `evict` changes one count and pushes the new entry. An entry is *valid* only if its count equals the current count of its value. `mode` pops stale tops until a valid entry (or nothing) is on top. Each operation pushes at most one entry and every entry is popped at most once, so the total cost is `O(log n)` amortised. Recomputing the mode by scanning all distinct values is `O(n)` per query.",
        signature=cls("ModeBoard", [], [
            ("push", [("value", "int")], "void"),
            ("evict", [], "int"),
            ("mode", [], "int"),
        ]),
        samples=[
            ([["ModeBoard", "push", "push", "push", "mode", "evict", "mode", "evict", "mode"],
              [[], [4], [9], [9], [], [], [], [], []]],
             "Board [4,9,9]: mode 9. Evicting 4 leaves [9,9] (mode 9); evicting 9 leaves [9]."),
            ([["ModeBoard", "push", "push", "mode", "evict", "evict", "evict", "mode"],
              [[], [8], [3], [], [], [], [], []]],
             "8 and 3 tie with one occurrence each, so the smaller value 3 is the mode. After both are evicted the board is empty."),
        ],
        hidden=lambda rng: [
            [["ModeBoard", "mode", "evict"], [[], [], []]],
            [["ModeBoard", "push", "mode", "evict", "mode", "push", "mode"], [[], [5], [], [], [], [2], []]],
            [["ModeBoard", "push", "push", "push", "push", "mode", "evict", "mode", "evict", "mode"], [[], [3], [1], [3], [1], [], [], [], [], []]],
            _mode_ops(rng, 60, [1, 2, 3, 4], 0.5, 0.25),
            _mode_ops(rng, 2000, list(range(1, 30)), 0.5, 0.3),
            _mode_ops(rng, 100000, list(range(1, 100)), 0.5, 0.2),
            _mode_ops(rng, 100000, [rng.randint(1, 10**9) for _ in range(40000)], 0.55, 0.1),
            _mode_ops(rng, 100000, [1, 2], 0.45, 0.45),
            _mode_ops(rng, 100000, list(range(1, 3000)), 0.4, 0.4),
        ],
        reference='''
class ModeBoard:
    def __init__(self):
        self.q = collections.deque()
        self.cnt = {}
        self.h = []

    def push(self, value: int) -> None:
        self.q.append(value)
        c = self.cnt.get(value, 0) + 1
        self.cnt[value] = c
        heapq.heappush(self.h, (-c, value))

    def evict(self) -> int:
        if not self.q:
            return -1
        v = self.q.popleft()
        c = self.cnt[v] - 1
        if c:
            self.cnt[v] = c
            heapq.heappush(self.h, (-c, v))
        else:
            del self.cnt[v]
        return v

    def mode(self) -> int:
        while self.h:
            c, v = self.h[0]
            if self.cnt.get(v, 0) == -c:
                return v
            heapq.heappop(self.h)
        return -1
''',
    ),
    # ----------------------------------------------------------- BACKTRACKING
    problem(
        slug="gentle-slope-codes",
        title="Gentle Slope Codes",
        difficulty="EASY",
        topics=["backtracking"],
        tags=["backtracking", "strings", "enumeration"],
        statement="""
A lock uses `n`-digit codes (leading zeros are allowed). A code is *acceptable* when

1. any two neighbouring digits differ by **at most `d`**, and
2. all its digits add up to exactly `s`.

Return every acceptable code as a string of length `n`, in any order. If there is none, return an empty list.
""",
        constraints="- `1 <= n <= 9`\n- `0 <= d <= 9`\n- `0 <= s <= 81`\n- The tests keep the number of codes small enough for the output to stay under about 200 KB.",
        hints=["Build the code digit by digit and carry the remaining sum.", "A partial code is hopeless when the remaining sum is negative or larger than `9` times the number of digits still to place."],
        editorial="Depth-first search over positions. At each position try the digits `0..9` that are within `d` of the previous digit, subtracting from the remaining sum. Prune a branch when the remaining sum is below `0` or above `9 * (digits left)`. With the pruning, every explored prefix can be completed to a valid code, so the work is proportional to the output size times `n`, while trying all `10^n` strings is up to a billion checks.",
        signature=fn("slopeCodes", [("n", "int"), ("d", "int"), ("s", "int")], "list<string>"),
        samples=[
            ([3, 1, 4], "Three digits, neighbours differ by at most 1, sum 4: the digits must be 1, 1, 2 in some order, giving 112, 121 and 211 (a 0 would force a 3 or two 2s that are too far from it)"),
            ([2, 0, 6], "Equal digits are forced: only 33."),
        ],
        checker="ANY_ORDER",
        hidden=lambda rng: [
            [1, 3, 5], [1, 0, 10], [3, 0, 7], [4, 9, 0], [9, 0, 18], [9, 9, 81], [5, 1, 9], [9, 1, 40],
            [9, 2, 10], [9, 9, 6], [9, 2, 70], [6, 2, 3], [9, 9, 80],
        ],
        reference='''
class Solution:
    def slopeCodes(self, n: int, d: int, s: int) -> List[str]:
        out = []
        cur = []

        def dfs(i, left, prev):
            if left < 0 or left > 9 * (n - i):
                return
            if i == n:
                out.append("".join(cur))
                return
            for x in range(10):
                if prev >= 0 and abs(x - prev) > d:
                    continue
                cur.append(chr(48 + x))
                dfs(i + 1, left - x, x)
                cur.pop()

        dfs(0, s, -1)
        return out
''',
    ),
    problem(
        slug="divisor-ladders",
        title="Divisor Ladders",
        difficulty="MEDIUM",
        topics=["backtracking", "math-geometry"],
        tags=["backtracking", "divisors", "enumeration"],
        statement="""
A *ladder* to the number `n` is a list of integers `[a1, a2, ..., ak]` such that

- `a1 >= 2`,
- `a1 < a2 < ... < ak = n`, and
- every rung divides the next one: `a1 | a2`, `a2 | a3`, and so on.

(A ladder may have a single rung, `[n]`.)

Return all ladders to `n`, in any order. If `n = 1` there is none, so return an empty list.
""",
        constraints="- `1 <= n <= 10^9`\n- The tests keep the number of ladders small enough for the output to stay under about 200 KB.",
        hints=["Every rung must divide `n`, so list the divisors of `n` first (trial division up to `sqrt(n)`).", "Extend a partial ladder with any larger divisor that is a multiple of the last rung; it can always be completed by jumping straight to `n`."],
        editorial="Find all divisors of `n` greater than 1 by trial division up to `sqrt(n)` (about `31623` steps). Run a DFS: from the current top rung `c` try every larger divisor `d` with `d % c == 0`; when the rung equals `n` record the ladder. Every divisor chain can be completed (`c | n`), so no branch is wasted and the work is proportional to the output. Walking through all integers `2..n` is `10^9` steps.",
        signature=fn("divisorLadders", [("n", "int")], "list<list<int>>"),
        samples=[
            ([12], "Ladders to 12: [12], [2,12], [3,12], [4,12], [6,12], [2,4,12], [2,6,12], [3,6,12]. (Note [2,4,12] is valid: 2|4 and 4|12.)"),
            ([7], "7 is prime, so only [7]."),
        ],
        checker="ANY_ORDER",
        hidden=lambda rng: [
            [1], [2], [60], [360], [720], [2048], [4096], [30030], [7 ** 10], [999999937], [2310],
        ],
        reference='''
class Solution:
    def divisorLadders(self, n: int) -> List[List[int]]:
        ds = []
        i = 1
        while i * i <= n:
            if n % i == 0:
                ds.append(i)
                if i * i != n:
                    ds.append(n // i)
            i += 1
        ds = sorted(d for d in ds if d > 1)
        out = []
        cur = []

        def dfs(c):
            if c == n:
                out.append(cur[:])
                return
            for d in ds:
                if d > c and d % c == 0:
                    cur.append(d)
                    dfs(d)
                    cur.pop()

        for a in ds:
            cur.append(a)
            dfs(a)
            cur.pop()
        return out
''',
    ),
    problem(
        slug="harmonic-row",
        title="Harmonic Row",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "permutations", "lexicographic"],
        statement="""
A musician wants to line up `n` distinct tiles chosen from the tiles numbered `1..m`. Two neighbouring tiles sound *harmonic* only if the **sum** of their numbers is one of the allowed values in `sums`.

Return the **lexicographically smallest** row (compare tile by tile from the left) of `n` distinct tiles in which every pair of neighbours is harmonic. If no such row exists, return an empty array.

A row of a single tile is always valid.
""",
        constraints="- `1 <= n <= m <= 22`\n- `0 <= sums.length <= 50`, `1 <= sums[i] <= 100`",
        hints=["Place tiles from left to right, always trying the smaller tile first: the first complete row you reach is the smallest one.", "Mark used tiles in an array (or a bitmask) and look up allowed sums in a boolean table.", "When a branch fails, undo the last tile and try the next number."],
        editorial="Backtracking in increasing tile order. Keep a `used` table and a boolean table `ok[sum]`. At depth `i` try each unused tile `x` from `1` to `m` such that `ok[last + x]`; recurse; undo on failure. Because tiles are tried in ascending order at every depth, the first complete row found is the lexicographically smallest, so the search can stop immediately. Enumerating all `m! / (m-n)!` rows and filtering them is hopeless for `m = 22`.",
        signature=fn("harmonicRow", [("m", "int"), ("n", "int"), ("sums", "int[]")], "int[]"),
        samples=[
            ([5, 3, [3, 5, 7]], "1 then 2 (sum 3), then 3 (sum 5): [1, 2, 3]."),
            ([4, 4, [5]], "Only pairs summing to 5 can be neighbours, but 1+4 and 2+3 cannot chain into four tiles, so there is no row."),
        ],
        hidden=lambda rng: [
            [1, 1, []], [3, 2, []], [6, 6, [3, 5, 7, 9, 11]], [22, 22, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]],
            [20, 19, [4, 7, 12, 14, 17, 19, 33, 38]], [18, 18, [4, 5, 11, 13, 23, 27, 31]], [20, 20, [4, 11, 17, 19, 23, 33, 37]],
            [14, 14, [9, 13, 17, 21, 25]], [10, 10, [3, 5, 7]], [22, 18, [3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 41, 43]],
        ],
        reference='''
class Solution:
    def harmonicRow(self, m: int, n: int, sums: List[int]) -> List[int]:
        ok = [False] * 205
        for s in sums:
            ok[s] = True
        used = [False] * (m + 1)
        cur = []

        def dfs():
            if len(cur) == n:
                return True
            for x in range(1, m + 1):
                if used[x]:
                    continue
                if cur and not ok[cur[-1] + x]:
                    continue
                used[x] = True
                cur.append(x)
                if dfs():
                    return True
                cur.pop()
                used[x] = False
            return False

        return cur[:] if dfs() else []
''',
    ),
    # ----------------------------------------------------------------- GRAPHS
    problem(
        slug="exact-hop-guests",
        title="Exact Hop Guests",
        difficulty="EASY",
        topics=["graphs"],
        tags=["graphs", "bfs", "shortest-path"],
        statement="""
A village has `n` houses numbered `0..n-1` and two-way footpaths `roads[i] = [a, b]`. A message starts at house `start`; each hop passes it along one footpath.

A house is *exactly `k` hops away* if the **fewest** footpaths needed to walk from `start` to it equals `k`. Return the numbers of all such houses in **increasing order**. If there are none, return an empty array. (For `k = 0` the answer is just `[start]`.)

Footpaths may be repeated between the same pair of houses, and a footpath may lead from a house to itself.
""",
        constraints="- `1 <= n <= 10^5`\n- `0 <= roads.length <= 10^5`\n- `0 <= a, b, start < n`\n- `0 <= k <= n`",
        hints=["Shortest distances in a graph without weights: breadth-first search.", "After the search, collect the houses whose distance equals `k`; remember the unreachable ones are never at distance `k`."],
        editorial="Run a breadth-first search from `start`, recording each house's distance (unreached houses stay at `-1`). Then scan houses in order `0..n-1` and keep those with distance exactly `k`; scanning in index order already yields the sorted answer. Cost `O(n + m)`.",
        signature=fn("guestsAtHops", [("n", "int"), ("roads", "int[][]"), ("start", "int"), ("k", "int")], "int[]"),
        samples=[
            ([6, [[0, 1], [0, 2], [1, 3], [2, 3], [3, 4]], 0, 2], "Distances from 0: houses 1,2 at 1; house 3 at 2; house 4 at 3; house 5 is unreachable. Only house 3 is two hops away."),
            ([6, [[0, 1], [0, 2], [1, 3], [2, 3], [3, 4]], 3, 1], "House 3 is next to 1, 2 and 4."),
        ],
        hidden=lambda rng: [
            [1, [], 0, 0],
            [1, [[0, 0]], 0, 1],
            [4, [[0, 1], [1, 0], [1, 1]], 1, 1],
            [5, [[0, 1], [2, 3]], 0, 1],
            [8, [[0, 1], [1, 2], [2, 3], [3, 4]], 0, 7],
            _hop_case(rng, 30, 45, 3),
            _hop_case(rng, 2000, 2500, 6, connected=False),
            _hop_case(rng, 100000, 100000, 20),
            _hop_case(rng, 100000, 99999, 1000),
            [100000, _path_edges(rng, 100000)[0], 0, 99999],
            _hop_case(rng, 100000, 60000, 4, connected=False),
        ],
        reference='''
class Solution:
    def guestsAtHops(self, n: int, roads: List[List[int]], start: int, k: int) -> List[int]:
        adj = [[] for _ in range(n)]
        for a, b in roads:
            adj[a].append(b)
            adj[b].append(a)
        dist = [-1] * n
        dist[start] = 0
        q = [start]
        for u in q:
            for v in adj[u]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return [i for i in range(n) if dist[i] == k]
''',
    ),
    problem(
        slug="rhythm-route",
        title="Rhythm Route",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graphs", "bfs", "state-space"],
        statement="""
A parade moves between `n` squares numbered `0..n-1` along two-way streets `roads[i] = [a, b]`. The band starts at square `0` and must finish at square `n-1`. Its drummer insists that the **number of streets walked is a multiple of `k`** (so the beat lines up at the finish).

The band may walk any route, including turning back and passing through the same square or street several times; every street walked counts, each time.

Return the smallest possible number of streets walked, or `-1` if no walk satisfies the drummer. If `n = 1` the band is already at the finish and the answer is `0`.
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `0 <= roads.length <= 10^5`\n- `0 <= a, b < n`\n- `1 <= k <= 5`",
        hints=["Plain shortest paths ignore the divisibility rule. What extra information must a position remember?", "Search over pairs `(square, steps so far mod k)`.", "The answer is the distance to `(n-1, 0)`."],
        editorial="A walk's length only matters modulo `k` for the final condition, so run BFS on the product graph whose states are `(square, steps mod k)`; a street from `a` to `b` moves `(a, r)` to `(b, (r+1) % k)` (and symmetrically). The BFS distance to `(n-1, 0)` is the answer (`-1` if unreached). There are `n*k` states and `2*m*k` transitions, so the search is `O(k * (n + m))`. Enumerating walks directly explodes exponentially.",
        signature=fn("rhythmRoute", [("n", "int"), ("roads", "int[][]"), ("k", "int")], "int"),
        samples=[
            ([4, [[0, 1], [1, 2], [2, 3]], 3], "The only simple route has 3 streets, a multiple of 3."),
            ([3, [[0, 1], [1, 2], [0, 2]], 2], "The direct street has length 1, which is odd; walking 0-1-2 uses 2 streets."),
            ([2, [[0, 1]], 2], "Every walk from 0 to 1 uses an odd number of streets, so the beat never lines up."),
        ],
        hidden=lambda rng: [
            [1, [], 3],
            [1, [[0, 0]], 5],
            [2, [[0, 1]], 1],
            [3, [[0, 1]], 2],
            [5, [[0, 1], [1, 2], [2, 3], [3, 4]], 2],
            [5, [[0, 1], [1, 2], [2, 3], [3, 4], [1, 3]], 4],
            [40, _conn_edges(rng, 40, 20), 3],
            [3000, _conn_edges(rng, 3000, 500), 5],
            [50000, _conn_edges(rng, 50000, 50000), 5],
            [50000, _path_edges(rng, 50000)[0] and [[i, i + 1] for i in range(49999)], 5],
            [50000, _conn_edges(rng, 50000, 0), 4],
            [50000, _rand_edges(rng, 50000, 60000), 3],
        ],
        reference='''
class Solution:
    def rhythmRoute(self, n: int, roads: List[List[int]], k: int) -> int:
        if n == 1:
            return 0
        adj = [[] for _ in range(n)]
        for a, b in roads:
            adj[a].append(b)
            adj[b].append(a)
        dist = [-1] * (n * k)
        dist[0] = 0
        q = [0]
        target = (n - 1) * k
        for s in q:
            if s == target:
                return dist[s]
            u, r = divmod(s, k)
            r2 = r + 1
            if r2 == k:
                r2 = 0
            for v in adj[u]:
                t = v * k + r2
                if dist[t] < 0:
                    dist[t] = dist[s] + 1
                    q.append(t)
        return -1
''',
    ),
    problem(
        slug="collapsing-bridges",
        title="Collapsing Bridges",
        difficulty="HARD",
        topics=["graphs"],
        tags=["graphs", "union-find", "offline", "connectivity"],
        statement="""
An archipelago has `n` islands numbered `0..n-1` and `m` bridges, `links[i] = [a, b]` (bridges are two-way; several bridges may join the same pair, and a bridge may even loop back to the same island).

A storm destroys the bridges one at a time. The array `cutOrder` is a permutation of `0..m-1`: bridge `cutOrder[0]` falls first, then `cutOrder[1]`, and so on.

Return an array `ans` of length `m` where `ans[i]` is the number of **connected groups of islands** (an island with no bridges is a group by itself) after the first `i + 1` bridges of the storm have fallen.
""",
        constraints="- `1 <= n <= 10^5`\n- `0 <= m <= 10^5`\n- `0 <= a, b < n`\n- `cutOrder` is a permutation of `0..m-1`",
        hints=["Deleting edges is hard for a union-find structure, but adding edges is easy.", "Play the storm backwards: start with no bridges and rebuild them from the last to fall to the first.", "Record the group count before each rebuilt bridge."],
        editorial="Run time in reverse. After all `m` bridges have fallen there are `n` groups. Going from the end of `cutOrder` to the start, `ans[i]` equals the group count when only the bridges `cutOrder[i+1..]` exist; so first record the current count into `ans[i]`, then add bridge `cutOrder[i]` with union-find (decrement the count when it merges two groups). Total `O((n + m) * alpha)`. Recomputing components after every deletion is `O(m * (n + m))`.",
        signature=fn("groupsAfterStorm", [("n", "int"), ("links", "int[][]"), ("cutOrder", "int[]")], "int[]"),
        samples=[
            ([4, [[0, 1], [1, 2], [2, 3], [0, 2]], [3, 1, 0, 2]], "Losing 0-2 keeps everything connected (1 group). Then losing 1-2 leaves {0,1} and {2,3} (2); losing 0-1 gives 3; losing 2-3 gives 4."),
            ([3, [], []], "No bridges, nothing falls."),
        ],
        hidden=lambda rng: [
            [1, [], []],
            [1, [[0, 0]], [0]],
            [2, [[0, 1], [0, 1], [1, 0]], [1, 0, 2]],
            [5, [[0, 1], [3, 4]], [1, 0]],
            _cut_case(rng, 12, 20),
            _cut_case(rng, 500, 400),
            _cut_case(rng, 60000, 60000),
            _cut_case(rng, 100000, 100000, forest_like=True),
            _cut_case(rng, 100000, 40000),
            _cut_case(rng, 1000, 50000),
        ],
        reference='''
class Solution:
    def groupsAfterStorm(self, n: int, links: List[List[int]], cutOrder: List[int]) -> List[int]:
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        comps = n
        m = len(cutOrder)
        ans = [0] * m
        for i in range(m - 1, -1, -1):
            ans[i] = comps
            a, b = links[cutOrder[i]]
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                comps -= 1
        return ans
''',
    ),
    # --------------------------------------------------------- ADVANCED GRAPHS
    problem(
        slug="waiting-ferries",
        title="Waiting Ferries",
        difficulty="MEDIUM",
        topics=["advanced-graphs"],
        tags=["advanced-graphs", "dijkstra", "time-dependent"],
        statement="""
An island chain has `n` islands numbered `0..n-1`. Each ferry line is a one-way route `ferries[i] = [from, to, travel, period]`: a boat leaves `from` at times `0, period, 2*period, ...` and needs `travel` minutes to reach `to`. If you reach `from` at time `t`, you wait for the next departure at a time `>= t` (a boat leaving exactly at `t` can be boarded), and you arrive `travel` minutes after it leaves. Changing boats takes no time.

You stand on island `0` at time `0`. Return the earliest time at which you can be on island `n-1`, or `-1` if it is unreachable. If `n = 1`, the answer is `0`.
""",
        constraints="- `1 <= n <= 4 * 10^4`\n- `0 <= ferries.length <= 5 * 10^4`\n- `0 <= from, to < n`\n- `1 <= travel <= 1000`, `1 <= period <= 50`",
        hints=["Arriving earlier at an island is never worse: you can always wait for any later boat.", "So Dijkstra on arrival times works; only the edge cost changes with the current time.", "The departure time from time `t` is `ceil(t / period) * period`."],
        editorial="Waiting is allowed, so reaching an island earlier never hurts and the earliest arrival time at every island can be computed with Dijkstra's algorithm. When relaxing a ferry from island `u` reached at time `t`, the departure is `((t + period - 1) // period) * period` and the arrival is that plus `travel`. Complexity `O((n + m) log n)`.",
        signature=fn("earliestArrival", [("n", "int"), ("ferries", "int[][]")], "int"),
        samples=[
            ([3, [[0, 1, 3, 5], [1, 2, 2, 4], [0, 2, 20, 1]]], "Leave 0 at time 0, reach island 1 at 3, wait until 4, arrive at island 2 at 6 (the direct line takes 20)."),
            ([2, [[1, 0, 1, 1]]], "The only ferry goes the wrong way."),
        ],
        hidden=lambda rng: [
            [1, []],
            [2, [[0, 1, 5, 3], [0, 1, 4, 7]]],
            [3, [[0, 1, 1, 1], [1, 1, 1, 1], [0, 2, 100, 50]]],
            [4, [[0, 1, 2, 10], [1, 2, 2, 10], [2, 3, 2, 10], [0, 3, 40, 1]]],
            [5, [[0, 1, 1, 1], [2, 3, 1, 1]]],
            _ferries(rng, 12, 25, 10, 6),
            _ferries(rng, 2000, 6000, 1000, 50),
            _ferries(rng, 40000, 0, 1000, 50),
            _ferries(rng, 25000, 25000, 1000, 50),
            _ferries(rng, 25000, 15000, 5, 50),
            _ferries(rng, 40000, 40000, 1000, 50, backbone=False),
        ],
        reference='''
class Solution:
    def earliestArrival(self, n: int, ferries: List[List[int]]) -> int:
        if n == 1:
            return 0
        adj = [[] for _ in range(n)]
        for a, b, t, p in ferries:
            adj[a].append((b, t, p))
        INF = float("inf")
        dist = [INF] * n
        dist[0] = 0
        h = [(0, 0)]
        while h:
            d, u = heapq.heappop(h)
            if d > dist[u]:
                continue
            if u == n - 1:
                return d
            for v, t, p in adj[u]:
                nd = (d + p - 1) // p * p + t
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(h, (nd, v))
        return -1
''',
    ),
    problem(
        slug="cable-cut-rebuild-costs",
        title="Cable Cut Rebuild Costs",
        difficulty="HARD",
        topics=["advanced-graphs"],
        tags=["advanced-graphs", "minimum-spanning-tree", "union-find", "replacement-edges"],
        statement="""
A telecom company links `n` offices (numbered `0..n-1`) with `m` possible cables, `cables[i] = [a, b, cost]`: a two-way cable between offices `a` and `b` that costs `cost` to lay. Several cables may join the same pair of offices; no cable joins an office to itself. The full set of cables connects all offices.

For every cable `i`, imagine that cable **cannot be used** (a backhoe cut it before it was laid). The company would then lay the cheapest set of the remaining cables that still connects every office. Return an array `ans` of length `m` where `ans[i]` is the cost of that cheapest network, or `-1` if the other cables cannot connect all offices.

Each cable is considered on its own: the cuts do not accumulate.
""",
        constraints="- `1 <= n <= 3 * 10^4`\n- `n - 1 <= m <= 4 * 10^4` (for `n = 1`, `m = 0`)\n- `0 <= a, b < n`, `a != b`\n- `1 <= cost <= 10^6`\n- The cables connect all offices",
        hints=["Build one minimum spanning tree first. What happens to the answer if the removed cable is not in it?", "If a tree cable is removed, the tree falls apart in two pieces and one cheapest non-tree cable that crosses between them repairs it.", "Process non-tree cables from cheapest to dearest; each one is the best repair for every still-unassigned tree cable on the tree path between its ends. Skip over already-assigned tree edges with a union-find on the tree."],
        editorial="Compute an MST with Kruskal (total `T`). If cable `i` is not in the tree, the MST survives: `ans[i] = T`. If it is a tree cable of cost `w`, removing it splits the tree; the best new network is `T - w + r`, where `r` is the cheapest non-tree cable whose tree path contains cable `i` (`-1` if none). To find `r` for every tree cable, root the tree, sort non-tree cables by cost and for each one walk up from both ends, assigning its cost to every tree edge on the path that has no replacement yet, then contracting those edges with a union-find so each tree edge is handled once. Total `O(m log m)`. Recomputing an MST per cable is `O(m^2 log m)`.",
        signature=fn("rebuildCosts", [("n", "int"), ("cables", "int[][]")], "long[]"),
        samples=[
            ([3, [[0, 1, 1], [1, 2, 2], [0, 2, 5]]], "The MST uses the first two cables (cost 3). Without cable 0 the network costs 2+5=7; without cable 1 it costs 1+5=6; without cable 2 it is still 3."),
            ([2, [[0, 1, 4]]], "The only cable is a bridge."),
        ],
        hidden=lambda rng: [
            [1, []],
            [2, [[0, 1, 4], [1, 0, 4]]],
            [4, [[0, 1, 1], [1, 2, 1], [2, 3, 1]]],
            [4, [[0, 1, 2], [1, 2, 2], [2, 0, 2], [2, 3, 7], [3, 2, 9]]],
            _outage_case(rng, 10, 8, 1, 5),
            _outage_case(rng, 300, 400, 1, 3),
            _outage_case(rng, 3000, 3000, 1, 10**6),
            _outage_case(rng, 30000, 10000, 1, 10**6),
            _outage_case(rng, 30000, 10000, 1, 20),
            _outage_case(rng, 30000, 0, 1, 10**6),
            [30000, [[i, i + 1, rng.randint(1, 10**6)] for i in range(29999)] + [[0, 29999, 10**6]] + [[i, i + 2, 10**6] for i in range(0, 10000, 2)]],
        ],
        reference='''
class Solution:
    def rebuildCosts(self, n: int, cables: List[List[int]]) -> List[int]:
        m = len(cables)
        order = sorted(range(m), key=lambda i: cables[i][2])
        uf = list(range(n))

        def find(x):
            while uf[x] != x:
                uf[x] = uf[uf[x]]
                x = uf[x]
            return x

        intree = [False] * m
        total = 0
        adj = [[] for _ in range(n)]
        for i in order:
            a, b, w = cables[i]
            ra, rb = find(a), find(b)
            if ra != rb:
                uf[ra] = rb
                intree[i] = True
                total += w
                adj[a].append((b, i))
                adj[b].append((a, i))
        parent = [-1] * n
        pedge = [-1] * n
        depth = [0] * n
        seen = [False] * n
        if n:
            seen[0] = True
            stack = [0]
            while stack:
                u = stack.pop()
                for v, i in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        parent[v] = u
                        pedge[v] = i
                        depth[v] = depth[u] + 1
                        stack.append(v)
        jump = list(range(n))

        def top(x):
            r = x
            while jump[r] != r:
                r = jump[r]
            while jump[x] != r:
                jump[x], x = r, jump[x]
            return r

        rep = [-1] * m
        for i in order:
            if intree[i]:
                continue
            a, b, w = cables[i]
            a, b = top(a), top(b)
            while a != b:
                if depth[a] < depth[b]:
                    a, b = b, a
                rep[pedge[a]] = w
                jump[a] = parent[a]
                a = top(a)
        ans = [0] * m
        for i in range(m):
            if not intree[i]:
                ans[i] = total
            elif rep[i] < 0:
                ans[i] = -1
            else:
                ans[i] = total - cables[i][2] + rep[i]
        return ans
''',
    ),
]
