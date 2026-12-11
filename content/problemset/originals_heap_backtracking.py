"""
CodeForge originals: heap and backtracking problems (new scenarios, new tasks).
"""
from cf import problem, fn, cls


# ---------------------------------------------------------------------------
# generators
# ---------------------------------------------------------------------------
def _triage_ops(rng, n_ops, pre, id_hi, sev_hi, p_report=0.5):
    ops, args = ["TriageDesk"], [[]]
    pending = 0
    for i in range(n_ops):
        if i < pre or rng.random() < p_report:
            ops.append("report")
            args.append([rng.randint(1, id_hi), rng.randint(1, sev_hi)])
            pending += 1
        elif rng.random() < 0.15:
            ops.append("waiting")
            args.append([])
        else:
            ops.append("dispatch")
            args.append([])
            pending = max(0, pending - 1)
    return [ops, args]


def _customers(rng, n, t_max, d_max):
    arr = sorted(rng.randint(0, t_max) for _ in range(n))
    return [[a, rng.randint(1, d_max)] for a in arr]


def _ledger_ops(rng, t, n_ops, lo, hi, p_record=0.6):
    ops, args = ["TrimmedLedger"], [[t]]
    for _ in range(n_ops):
        if rng.random() < p_record:
            ops.append("record")
            args.append([rng.randint(lo, hi)])
        else:
            ops.append("trimmedTotal")
            args.append([])
    return [ops, args]


def _pairs(rng, n, m):
    s = set()
    cap = n * (n - 1) // 2
    m = min(m, cap)
    while len(s) < m:
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            s.add((min(a, b), max(a, b)))
    return [list(p) for p in sorted(s)]


def _grid(rng, r, c, lo=-9, hi=9):
    return [[rng.randint(lo, hi) for _ in range(c)] for _ in range(r)]


def _board(rng, r, c, p_block):
    return ["".join("#" if rng.random() < p_block else "." for _ in range(c)) for _ in range(r)]


def _beacons(rng, rooms, count, lo, hi):
    out = []
    for _ in range(count):
        k = rng.randint(lo, hi)
        out.append(sorted(rng.sample(range(rooms), min(k, rooms))))
    # make sure every room is covered at least once
    covered = set(r for b in out for r in b)
    for r in range(rooms):
        if r not in covered:
            out[rng.randrange(count)].append(r)
    return [sorted(set(b)) for b in out]


PROBLEMS = [
    # ------------------------------------------------------------------ HEAP
    problem(
        slug="running-podium-points",
        title="Running Podium Points",
        difficulty="EASY",
        topics=["heap"],
        tags=["heap", "streaming"],
        statement="""
A quiz show posts every contestant's score the moment it comes in. The host wants a live "podium total": after each new score arrives, the sum of the **three highest scores seen so far** (counting repeated values separately). If fewer than three scores have arrived, the podium total is simply the sum of all of them.

Given the scores in arrival order, return the podium total after each arrival.
""",
        constraints="- `1 <= scores.length <= 10^5`\n- `-10^6 <= scores[i] <= 10^6`",
        hints=["Only the three best scores can ever matter; everything else can be forgotten.", "Keep a small min-heap of size three. Its smallest element is the one that gets kicked out when a better score arrives."],
        editorial="Maintain a min-heap with at most three elements and the running sum of its contents. A new score is pushed while the heap has room; otherwise it replaces the heap top only if it is larger, and the sum changes by the difference. Record the sum after every score. Each step is O(log 3), so the whole run is O(n).",
        signature=fn("runningPodium", [("scores", "int[]")], "int[]"),
        samples=[
            ([[4, 10, 3, 8, 1]], "Totals: 4, 14, 17, then 10+8+4 = 22, then still 22."),
            ([[-5, -2]], "Fewer than three scores: just add them up."),
        ],
        hidden=lambda rng: [
            [[7]], [[-3, -3, -3, -3]], [[5, 5, 5, 5, 5, 5]], [[1, 2, 3, 4, 5, 6, 7]], [[9, 8, 7, 6, 5, 4]],
            [[rng.randint(-20, 20) for _ in range(40)]],
            [[rng.randint(-10**6, 10**6) for _ in range(100000)]],
            [[i for i in range(100000)]],
            [[100000 - i for i in range(100000)]],
        ],
        reference='''
class Solution:
    def runningPodium(self, scores: List[int]) -> List[int]:
        heap = []
        total = 0
        out = []
        for s in scores:
            if len(heap) < 3:
                heapq.heappush(heap, s)
                total += s
            elif s > heap[0]:
                total += s - heapq.heapreplace(heap, s)
            out.append(total)
        return out
''',
    ),
    problem(
        slug="rescue-triage-desk",
        title="Rescue Triage Desk",
        difficulty="EASY",
        topics=["heap"],
        tags=["heap", "design", "priority-queue"],
        statement="""
A rescue hotline logs incoming calls and dispatches a team to the most urgent one whenever a team is free.

Implement `TriageDesk`:

- `TriageDesk()` starts with no waiting calls.
- `report(callId, severity)` logs a new waiting call.
- `dispatch()` removes the waiting call with the **highest severity** and returns its `callId`. If several waiting calls share that severity, the one that was reported **earliest** goes first. Returns `-1` if nothing is waiting.
- `waiting()` returns how many calls are currently waiting.

Tests list the operations and their arguments; the expected output lists each operation's result (`null` for the constructor and `report`).
""",
        constraints="- At most `6 * 10^4` operations in total.\n- `1 <= callId <= 10^6` (ids may repeat; each `report` is a separate call)\n- `1 <= severity <= 10^6`",
        hints=["A heap orders by one key; here the ordering has a tie-breaker. What can you store in each heap entry?", "Give every report an increasing sequence number and use `(-severity, sequence)` as the heap key."],
        editorial="Store `(-severity, sequence, callId)` in a min-heap, where `sequence` counts reports. The heap top is then the highest severity, earliest report. `report` and `dispatch` are O(log n); `waiting` is the heap size. Scanning a list for the best call on every dispatch costs O(n) and is too slow for tens of thousands of calls.",
        signature=cls("TriageDesk", [], [
            ("report", [("callId", "int"), ("severity", "int")], "void"),
            ("dispatch", [], "int"),
            ("waiting", [], "int"),
        ]),
        samples=[
            ([["TriageDesk", "report", "report", "report", "dispatch", "dispatch", "waiting", "dispatch", "dispatch"],
              [[], [7, 3], [9, 5], [4, 5], [], [], [], [], []]],
             "Calls 9 and 4 tie at severity 5; 9 was reported first. Then 4, then the severity-3 call 7, then nothing is left (-1)."),
        ],
        hidden=lambda rng: [
            [["TriageDesk", "dispatch", "waiting"], [[], [], []]],
            [["TriageDesk", "report", "dispatch", "dispatch", "waiting"], [[], [1, 1], [], [], []]],
            [["TriageDesk", "report", "report", "report", "dispatch", "dispatch", "dispatch"], [[], [5, 2], [5, 2], [6, 2], [], [], []]],
            _triage_ops(rng, 60, 5, 20, 5),
            _triage_ops(rng, 2000, 100, 1000, 1000),
            _triage_ops(rng, 20000, 3000, 10**6, 10**6, 0.55),
            _triage_ops(rng, 60000, 35000, 10**6, 50, 0.4),
            _triage_ops(rng, 60000, 30000, 10**6, 10**6, 0.45),
        ],
        reference='''
class TriageDesk:
    def __init__(self):
        self.h = []
        self.seq = 0

    def report(self, callId: int, severity: int) -> None:
        heapq.heappush(self.h, (-severity, self.seq, callId))
        self.seq += 1

    def dispatch(self) -> int:
        if not self.h:
            return -1
        return heapq.heappop(self.h)[2]

    def waiting(self) -> int:
        return len(self.h)
''',
    ),
    problem(
        slug="checkout-lane-dispatch",
        title="Checkout Lane Dispatch",
        difficulty="MEDIUM",
        topics=["heap"],
        tags=["heap", "simulation", "scheduling"],
        statement="""
A store has `lanes` checkout lanes numbered `0..lanes-1`, all empty at time `0`. Customers arrive in the order given: `customers[i] = [arrival, duration]`, where arrivals never decrease along the array.

When a customer arrives, a lane is *idle* if its previous customer has finished by then (finish time `<=` arrival). The customer picks a lane by these rules:

1. If any lane is idle, take the idle lane with the **smallest number**.
2. Otherwise take the lane that becomes free **soonest** (smallest finish time; ties go to the smaller lane number) and wait for it.

Service starts at `max(arrival, lane's finish time)` and lasts `duration`. Customers with equal arrival times are handled in array order.

Return, for every customer, the number of the lane that served them.
""",
        constraints="- `1 <= lanes <= 10^4`\n- `1 <= customers.length <= 6 * 10^4`\n- `0 <= arrival <= 10^6`, arrivals are in non-decreasing order\n- `1 <= duration <= 2 * 10^4`",
        hints=["You need two different views of the lanes: which ones are idle (by number) and which ones are busy (by finish time).", "Before serving a customer, move every busy lane whose finish time is `<= arrival` into the idle set."],
        editorial="Keep two heaps: `idle` ordered by lane number and `busy` ordered by `(finishTime, lane)`. For each customer, pop from `busy` into `idle` every lane finished by the arrival time. If `idle` is non-empty, take its smallest lane and start at the arrival time; otherwise take the top of `busy` and start at its finish time. Push the lane back into `busy` with its new finish time. Each customer does O(log lanes) amortised work, instead of O(lanes) for a linear scan.",
        signature=fn("assignLanes", [("lanes", "int"), ("customers", "int[][]")], "int[]"),
        samples=[
            ([2, [[0, 5], [1, 2], [2, 1], [6, 1]]], "Lane 0 takes the first customer (until 5), lane 1 the second (until 3). The third waits for lane 1 (free at 3). The fourth arrives at 6 when both are idle, so lane 0 wins."),
            ([3, [[4, 1]]], "A single customer picks the lowest idle lane."),
        ],
        hidden=lambda rng: [
            [1, [[0, 3], [1, 1], [2, 4]]],
            [5, _customers(rng, 50, 30, 10)],
            [100, _customers(rng, 20, 50, 5)],
            [3, [[0, 5]] * 20],
            [4, [[10, 1]] * 12 + [[11, 1]] * 12],
            [1000, _customers(rng, 5000, 1000, 5000)],
            [4000, _customers(rng, 60000, 300000, 20000)],
            [2, _customers(rng, 60000, 1000, 10)],
            [4000, _customers(rng, 60000, 10**6, 100)],
        ],
        reference='''
class Solution:
    def assignLanes(self, lanes: int, customers: List[List[int]]) -> List[int]:
        idle = list(range(lanes))
        heapq.heapify(idle)
        busy = []
        out = []
        for arrival, duration in customers:
            while busy and busy[0][0] <= arrival:
                heapq.heappush(idle, heapq.heappop(busy)[1])
            if idle:
                lane = heapq.heappop(idle)
                start = arrival
            else:
                start, lane = heapq.heappop(busy)
            heapq.heappush(busy, (start + duration, lane))
            out.append(lane)
        return out
''',
    ),
    problem(
        slug="coupon-stack-checkout",
        title="Coupon Stack Checkout",
        difficulty="MEDIUM",
        topics=["heap"],
        tags=["heap", "greedy"],
        statement="""
You are buying `prices.length` items and hold `coupons` identical coupons. Using one coupon on an item removes **one third of its current price, rounded down**: a price `p` becomes `p - floor(p / 3)`. Coupons can be stacked on the same item (each one acts on the already reduced price), and a price below `3` is not changed by a coupon. You are not required to use every coupon.

Return the smallest possible total cost of all items after distributing your coupons optimally.
""",
        constraints="- `1 <= prices.length <= 10^5`\n- `1 <= prices[i] <= 10^6`\n- `0 <= coupons <= 2 * 10^5`",
        hints=["Each coupon is worth `floor(p/3)` on the item it lands on. Which item should receive the very next coupon?", "Applying a coupon never makes a later coupon on the same item more valuable, so always spend the next coupon where it saves the most right now."],
        editorial="The saving of a coupon is `floor(p/3)`, which grows with the current price `p`, and an item's later savings can only shrink. So a greedy choice is optimal: repeatedly give the next coupon to the item with the largest current price, using a max-heap. Stop when the coupons run out or the largest price is below 3 (no more savings). O((n + coupons) log n).",
        signature=fn("cheapestBasket", [("prices", "int[]"), ("coupons", "int")], "long"),
        samples=[
            ([[9, 6], 2], "Coupon on 9 gives 6; the best next target is a 6 -> 4. Total 6 + 4 = 10."),
            ([[2, 1], 5], "Prices below 3 cannot be reduced, so the total stays 3."),
        ],
        hidden=lambda rng: [
            [[5], 0],
            [[1000000], 100],
            [[3, 3, 3], 10],
            [[rng.randint(1, 100) for _ in range(10)], 15],
            [[rng.randint(1, 10**6) for _ in range(1000)], 5000],
            [[rng.randint(1, 10**6) for _ in range(100000)], 200000],
            [[10**6] * 100000, 200000],
            [[rng.randint(1, 10**6) for _ in range(100000)], 150000],
            [[rng.randint(1, 5) for _ in range(100000)], 200000],
        ],
        reference='''
class Solution:
    def cheapestBasket(self, prices: List[int], coupons: int) -> int:
        heap = [-p for p in prices]
        heapq.heapify(heap)
        total = sum(prices)
        for _ in range(coupons):
            p = -heap[0]
            s = p // 3
            if s == 0:
                break
            total -= s
            heapq.heapreplace(heap, -(p - s))
        return total
''',
    ),
    problem(
        slug="trimmed-ledger",
        title="Trimmed Ledger",
        difficulty="MEDIUM",
        topics=["heap"],
        tags=["heap", "design", "two-heaps"],
        statement="""
An auditor keeps a ledger of transaction amounts and wants to ignore outliers. Given a trimming size `t`, the **trimmed total** is the sum of all recorded amounts after discarding the `t` smallest and the `t` largest entries (equal amounts count as separate entries; any `t` of them may be the ones discarded, the sum is the same). If there are `2t` entries or fewer, nothing is left and the trimmed total is `0`.

Implement `TrimmedLedger`:

- `TrimmedLedger(t)` creates an empty ledger.
- `record(amount)` adds one entry.
- `trimmedTotal()` returns the current trimmed total.

Tests list the operations and their arguments; the expected output lists each operation's result (`null` for the constructor and `record`).
""",
        constraints="- `0 <= t <= 10^5`\n- At most `6 * 10^4` operations in total.\n- `-10^6 <= amount <= 10^6`",
        hints=["Keep the running total of everything, then subtract the `t` biggest and `t` smallest.", "A min-heap of the `t` largest and a max-heap of the `t` smallest, each with its own running sum, are enough. Where does an entry go when a heap overflows?"],
        editorial="Track `total`, a min-heap `top` of the t largest entries (with sum `st`) and a max-heap `bot` of the t smallest entries (sum `sb`). On `record`, push the amount into `top`; if it exceeds size t, its smallest element drops into `bot`; if `bot` overflows, its largest element leaves both heaps (it is a middle entry). The trimmed total is `total - st - sb`, which is automatically 0 while there are at most 2t entries. Every operation is O(log t).",
        signature=cls("TrimmedLedger", [("t", "int")], [
            ("record", [("amount", "int")], "void"),
            ("trimmedTotal", [], "long"),
        ]),
        samples=[
            ([["TrimmedLedger", "record", "record", "record", "trimmedTotal", "record", "trimmedTotal"],
              [[1], [5], [1], [9], [], [7], []]],
             "With t = 1, entries 1, 5, 9 leave only 5. After adding 7, entries 1, 5, 7, 9 leave 5 + 7 = 12."),
        ],
        hidden=lambda rng: [
            [["TrimmedLedger", "trimmedTotal", "record", "trimmedTotal"], [[0], [], [4], []]],
            [["TrimmedLedger", "record", "record", "record", "trimmedTotal"], [[0], [3], [-3], [3], []]],
            [["TrimmedLedger", "record", "record", "trimmedTotal", "record", "trimmedTotal"], [[2], [1], [1], [], [1], []]],
            _ledger_ops(rng, 3, 60, -20, 20),
            _ledger_ops(rng, 1, 2000, -1000, 1000),
            _ledger_ops(rng, 500, 5000, -10**6, 10**6),
            _ledger_ops(rng, 20000, 60000, -10**6, 10**6),
            _ledger_ops(rng, 5, 60000, -10**6, 10**6, 0.5),
            _ledger_ops(rng, 100000, 60000, -10**6, 10**6),
        ],
        reference='''
class TrimmedLedger:
    def __init__(self, t: int):
        self.t = t
        self.top = []
        self.bot = []
        self.total = 0
        self.st = 0
        self.sb = 0

    def record(self, amount: int) -> None:
        t = self.t
        self.total += amount
        heapq.heappush(self.top, amount)
        self.st += amount
        if len(self.top) > t:
            y = heapq.heappop(self.top)
            self.st -= y
            heapq.heappush(self.bot, -y)
            self.sb += y
            if len(self.bot) > t:
                z = -heapq.heappop(self.bot)
                self.sb -= z

    def trimmedTotal(self) -> int:
        return self.total - self.st - self.sb
''',
    ),
    problem(
        slug="cheapest-window-equalizer",
        title="Cheapest Window Equalizer",
        difficulty="HARD",
        topics=["heap", "sliding-window"],
        tags=["heap", "two-heaps", "sliding-window", "median"],
        statement="""
A mixing plant has a row of tanks with fill levels `levels[i]`. Pumping one unit into or out of a tank changes its level by exactly `1` and costs one credit.

The engineer will pick **one block of `w` consecutive tanks** and pump until all tanks in the block have the same level (any common integer level is allowed). Return the smallest total cost over all possible blocks.
""",
        constraints="- `1 <= w <= levels.length <= 10^5`\n- `-10^6 <= levels[i] <= 10^6`",
        hints=["For a fixed block, which common level minimises the sum of distances to the tanks?", "It is a median. Moving the window by one tank inserts one value and removes one; keep the lower half and upper half of the window in two heaps with their sums.", "Heaps cannot delete arbitrary elements cheaply: mark removals as pending and discard them when they reach a heap top."],
        editorial="The best common level for a block is its median `m`, giving cost `sum |x - m|`. Maintain a max-heap `lo` with the smaller half (size ceil(w/2)) and a min-heap `hi` with the larger half, together with their element sums. The cost of a window is `m*|lo| - sum(lo) + sum(hi) - m*|hi|` with `m = max(lo)`. Sliding the window adds the new tank, removes the old one with lazy deletion (a counter of pending removals per value, applied when a stale value surfaces at a heap top), and rebalances sizes. Every tank enters and leaves once, so the total is O(n log n). Re-sorting each block costs O(n w log w).",
        signature=fn("cheapestEqualize", [("levels", "int[]"), ("w", "int")], "long"),
        samples=[
            ([[1, 10, 2, 9], 2], "Blocks cost 9, 8 and 7; the last block [2, 9] is cheapest at 7."),
            ([[1, 10, 2, 9], 3], "Block [1, 10, 2] costs 9 (level 2); block [10, 2, 9] costs 8 (level 9). The minimum is 8."),
        ],
        hidden=lambda rng: [
            [[5], 1],
            [[3, 3, 3, 3], 4],
            [[1, 2, 3, 4, 5], 5],
            [[-4, 7, -4, 7, -4, 7], 1],
            [[rng.randint(-20, 20) for _ in range(30)], 5],
            [[rng.randint(-50, 50) for _ in range(200)], 6],
            [[rng.randint(-10**6, 10**6) for _ in range(100000)], 50000],
            [[rng.randint(-10**6, 10**6) for _ in range(60000)], 1001],
            [sorted(rng.randint(-10**6, 10**6) for _ in range(60000)), 30000],
            [[rng.randint(-3, 3) for _ in range(50000)], 7],
            [[rng.randint(-10**6, 10**6) for _ in range(100000)], 2],
        ],
        reference='''
class Solution:
    def cheapestEqualize(self, levels: List[int], w: int) -> int:
        lo, hi = [], []
        delayed = {}
        st = {"lsz": 0, "hsz": 0, "slo": 0, "shi": 0}

        def prune(h, neg):
            while h:
                v = -h[0] if neg else h[0]
                c = delayed.get(v, 0)
                if c > 0:
                    delayed[v] = c - 1
                    heapq.heappop(h)
                else:
                    break

        def balance():
            if st["lsz"] > st["hsz"] + 1:
                v = -lo[0]
                heapq.heappop(lo)
                heapq.heappush(hi, v)
                st["lsz"] -= 1
                st["hsz"] += 1
                st["slo"] -= v
                st["shi"] += v
                prune(lo, True)
            elif st["lsz"] < st["hsz"]:
                v = hi[0]
                heapq.heappop(hi)
                heapq.heappush(lo, -v)
                st["lsz"] += 1
                st["hsz"] -= 1
                st["slo"] += v
                st["shi"] -= v
                prune(hi, False)

        def add(x):
            if not lo or x <= -lo[0]:
                heapq.heappush(lo, -x)
                st["lsz"] += 1
                st["slo"] += x
            else:
                heapq.heappush(hi, x)
                st["hsz"] += 1
                st["shi"] += x
            balance()

        def remove(x):
            delayed[x] = delayed.get(x, 0) + 1
            if x <= -lo[0]:
                st["lsz"] -= 1
                st["slo"] -= x
                if x == -lo[0]:
                    prune(lo, True)
            else:
                st["hsz"] -= 1
                st["shi"] -= x
                if hi and x == hi[0]:
                    prune(hi, False)
            balance()

        best = None
        for i, x in enumerate(levels):
            add(x)
            if i >= w:
                remove(levels[i - w])
            if i >= w - 1:
                m = -lo[0]
                cost = m * st["lsz"] - st["slo"] + st["shi"] - m * st["hsz"]
                if best is None or cost < best:
                    best = cost
        return best
''',
    ),
    # ----------------------------------------------------------- BACKTRACKING
    problem(
        slug="quiet-lamp-ring",
        title="Quiet Lamp Ring",
        difficulty="EASY",
        topics=["backtracking"],
        tags=["backtracking", "strings", "enumeration"],
        statement="""
A circular garden path has `n` lamp posts, numbered `0..n-1`; post `i` is a neighbour of post `i+1`, and the last post is a neighbour of post `0`. (With a single post there are no neighbours; with two posts they are neighbours of each other.)

To keep the garden peaceful, exactly `k` lamps must be switched on and **no two neighbouring lamps may both be on**.

Return every valid arrangement as a string of length `n`, where character `i` is `'1'` if lamp `i` is on and `'0'` otherwise. The arrangements may be returned in any order. If there is none, return an empty list.
""",
        constraints="- `1 <= n <= 24`\n- `0 <= k <= n`\n- The tests keep the number of arrangements small enough for the output to stay under a couple of hundred kilobytes.",
        hints=["Decide lamp by lamp from left to right, remembering whether the previous one is on.", "The last lamp is also next to the first one, so it needs one extra check.", "Stop early if the lamps still to be switched on cannot fit in the remaining posts."],
        editorial="Backtrack over positions `0..n-1`, choosing on/off. Turning a lamp on is forbidden if the previous lamp is on, or if it is the last lamp (with `n > 1`) and lamp 0 is on. Prune when the remaining on-lamps exceed what the remaining positions can hold (at most `ceil(remaining / 2)`). Only valid prefixes are extended, so the work is proportional to the output size times `n`; trying all `2^n` strings is far too slow for `n = 24`.",
        signature=fn("lampArrangements", [("n", "int"), ("k", "int")], "list<string>"),
        samples=[
            ([4, 2], "Only opposite lamps may be on: \"1010\" and \"0101\"."),
            ([3, 2], "In a ring of three every pair is adjacent, so no arrangement exists."),
        ],
        checker="ANY_ORDER",
        hidden=lambda rng: [
            [1, 0], [1, 1], [2, 1], [2, 2], [3, 1], [6, 2], [8, 3], [12, 6], [12, 7], [10, 0], [20, 5], [23, 4], [24, 4], [24, 0],
        ],
        reference='''
class Solution:
    def lampArrangements(self, n: int, k: int) -> List[str]:
        out = []
        cur = []

        def dfs(i, left):
            if left > (n - i + 1) // 2:
                return
            if i == n:
                if left == 0:
                    out.append("".join(cur))
                return
            cur.append("0")
            dfs(i + 1, left)
            cur.pop()
            if left > 0:
                if not (i > 0 and cur[i - 1] == "1") and not (i == n - 1 and n > 1 and cur[0] == "1"):
                    cur.append("1")
                    dfs(i + 1, left - 1)
                    cur.pop()

        dfs(0, k)
        return out
''',
    ),
    problem(
        slug="smallest-quiet-seating",
        title="Smallest Quiet Seating",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "permutations", "lexicographic"],
        statement="""
`n` guests, numbered `0..n-1`, must be seated in a single row. Some pairs of guests argue constantly: each `clashes[i] = [a, b]` means guests `a` and `b` must **not** sit in neighbouring seats (they may sit anywhere else).

Among all seatings (permutations of `0..n-1`) that respect every clash, return the **lexicographically smallest** one, comparing seat by seat from the left. If no valid seating exists, return an empty list.
""",
        constraints="- `1 <= n <= 60`\n- `0 <= clashes.length <= 3 * n`\n- `0 <= a, b < n`, `a != b`; pairs are distinct.",
        hints=["Build the seating from the left, always trying the smallest unused guest first. The first complete seating you reach is the answer.", "When a choice leads to a dead end, undo it and try the next guest.", "Store the clashes per guest in a set so each adjacency check is O(1)."],
        editorial="Depth-first search over seat positions, trying guests in increasing order and skipping used guests and those who clash with the previous seat. Because candidates are tried in ascending order, the first complete arrangement found is lexicographically smallest, so the search can stop immediately. Dead ends are undone by backtracking. Listing all `n!` permutations and filtering is hopeless for `n` in the dozens.",
        signature=fn("quietestSeating", [("n", "int"), ("clashes", "int[][]")], "int[]"),
        samples=[
            ([4, [[0, 1], [1, 2]]], "Seating 0, 2, 3, 1 works; 0, 2, 1 would put the clashing pair 1 and 2 together, and 0, 1 is not allowed."),
            ([3, [[0, 1], [1, 2], [0, 2]]], "Everyone clashes with everyone: no seating."),
        ],
        hidden=lambda rng: [
            [1, []],
            [2, [[0, 1]]],
            [5, [[0, 1], [1, 2], [2, 3], [3, 4]]],
            [8, _pairs(rng, 8, 12)],
            [8, _pairs(rng, 8, 18)],
            [9, _pairs(rng, 9, 26)],
            [12, _pairs(rng, 12, 20)],
            [16, [[a, b] for a in range(8) for b in range(a + 1, 8)]],
            [30, _pairs(rng, 30, 90)],
            [60, [[0, b] for b in range(1, 58)] + [[58, 59]]],
            [60, _pairs(rng, 60, 180)],
        ],
        reference='''
class Solution:
    def quietestSeating(self, n: int, clashes: List[List[int]]) -> List[int]:
        bad = [set() for _ in range(n)]
        for a, b in clashes:
            bad[a].add(b)
            bad[b].add(a)
        used = [False] * n
        path = []

        def dfs():
            if len(path) == n:
                return True
            prev = bad[path[-1]] if path else ()
            for g in range(n):
                if used[g] or g in prev:
                    continue
                used[g] = True
                path.append(g)
                if dfs():
                    return True
                path.pop()
                used[g] = False
            return False

        return path if dfs() else []
''',
    ),
    problem(
        slug="treasure-trail-maximizer",
        title="Treasure Trail Maximizer",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "grid", "dfs"],
        statement="""
A hiker enters a rectangular ruin through the top-left cell `(0, 0)`. Each cell holds a value: positive for treasure, negative for a cursed toll.

The hiker walks from cell to cell, moving up, down, left or right, and may **never step on the same cell twice**. The hiker may stop at any cell. The score of a trail is the sum of the values of all cells on it, including the starting cell.

Return the highest score achievable.
""",
        constraints="- `1 <= rows, cols <= 6`, `rows * cols <= 36`\n- `-9 <= grid[r][c] <= 9`",
        hints=["The board is tiny, so explore trails with depth-first search, marking cells as visited and unmarking them when you return.", "Update the best score at every cell you reach, not only at dead ends: stopping early can be best.", "To prune, add the sum of all still-unvisited positive cells to the current score; if even that cannot beat the best so far, stop."],
        editorial="DFS from `(0,0)`: add the current cell, update the best score, recurse into unvisited neighbours, then unmark. A branch is cut when `current + (sum of unvisited positive cells) <= best`, which is a safe upper bound. The number of self-avoiding trails on a 6x6 board is large but finite; with pruning it runs comfortably within the limit.",
        signature=fn("bestTrail", [("grid", "int[][]")], "int"),
        samples=[
            ([[[1, -5, 2], [3, 4, -1]]], "Walk down, right, right, up: 1 + 3 + 4 - 1 + 2 = 9. Stopping after the 4 would only give 8."),
            ([[[-4]]], "One cell: the hiker must count the starting cell."),
        ],
        hidden=lambda rng: [
            [[[-3]]],
            [[[2, -1, 3, -2, 5]]],
            [[[-1, -2], [-3, -4]]],
            [_grid(rng, 3, 3)],
            [_grid(rng, 4, 4)],
            [_grid(rng, 5, 5)],
            [_grid(rng, 6, 6)],
            [_grid(rng, 6, 6, -9, 3)],
            [_grid(rng, 6, 6, -3, 9)],
            [[[-9] * 6 for _ in range(6)]],
            [[[9] * 6 for _ in range(6)]],
            [_grid(rng, 1, 6)],
        ],
        reference='''
class Solution:
    def bestTrail(self, grid: List[List[int]]) -> int:
        R, C = len(grid), len(grid[0])
        seen = [[False] * C for _ in range(R)]
        pos_left = sum(v for row in grid for v in row if v > 0)
        best = -10**9

        def dfs(r, c, total):
            nonlocal best, pos_left
            v = grid[r][c]
            total += v
            if v > 0:
                pos_left -= v
            seen[r][c] = True
            if total > best:
                best = total
            if total + pos_left > best:
                for dr, dc in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < R and 0 <= nc < C and not seen[nr][nc]:
                        dfs(nr, nc, total)
            seen[r][c] = False
            if v > 0:
                pos_left += v

        dfs(0, 0, 0)
        return best
''',
    ),
    problem(
        slug="ring-melody-paths",
        title="Ring Melody Paths",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "paths", "enumeration"],
        statement="""
A toy instrument has `m` keys arranged in a ring, numbered `0..m-1`. From key `p` you may jump by any amount listed in `steps` (positive or negative), landing on key `(p + step) mod m`.

A *melody* is a sequence of exactly `notes` keys that starts at key `start`, ends at key `end`, where every consecutive pair is connected by an allowed jump, and **no key is played twice**.

Return all melodies, each as a list of keys, in any order. Two melodies are different if their key sequences differ (different step values that land on the same key do not create extra melodies).
""",
        constraints="- `2 <= m <= 16`\n- `1 <= steps.length <= 10`, `-100 <= steps[i] <= 100`\n- `0 <= start, end < m`\n- `1 <= notes <= m`\n- The tests keep the number of melodies small enough for the output to stay under a couple of hundred kilobytes.",
        hints=["Walk the melody one note at a time; keep a visited array for the keys.", "Reduce each step to `step mod m` and drop duplicates (and jumps that land back on the same key) before searching.", "The end key may only be played as the very last note, so skip it earlier."],
        editorial="Normalise the jumps to the distinct values `step mod m` other than 0. Depth-first search from `start`, extending the path with any unvisited key reachable by one jump; keep the end key out of the path until the final note and record the path when it has `notes` keys and ends at `end`. The visited constraint and the fixed length keep the search tree small compared with generating all sequences of keys.",
        signature=fn("melodies", [("m", "int"), ("steps", "int[]"), ("start", "int"), ("end", "int"), ("notes", "int")], "list<list<int>>"),
        samples=[
            ([6, [1, 2], 0, 3, 3], "Jumps +1/+2: 0, 1, 3 and 0, 2, 3 both end at key 3."),
            ([5, [2], 0, 1, 3], "Jumping by 2 from 0 visits 0, 2, 4; the third note is 4, not 1."),
        ],
        checker="ANY_ORDER",
        hidden=lambda rng: [
            [4, [1], 2, 2, 1],
            [4, [1], 0, 0, 2],
            [12, [1], 0, 3, 4],
            [12, [-1, 5], 0, 7, 5],
            [8, [1, 2, 3], 0, 7, 8],
            [10, [1, -1, 3, -3, 4], 2, 9, 7],
            [12, [2, -2, 5, 7, -5, 100, 0], 1, 6, 9],
            [14, [1, 3, 5, -4], 0, 13, 10],
            [16, [1, -1, 6], 3, 11, 12],
            [16, [3, 5, -2], 0, 0, 7],
        ],
        reference='''
class Solution:
    def melodies(self, m: int, steps: List[int], start: int, end: int, notes: int) -> List[List[int]]:
        jumps = sorted({s % m for s in steps} - {0})
        out = []
        path = [start]
        used = [False] * m
        used[start] = True

        def dfs(p):
            if len(path) == notes:
                if p == end:
                    out.append(path[:])
                return
            for j in jumps:
                q = (p + j) % m
                if used[q]:
                    continue
                if q == end and len(path) + 1 < notes:
                    continue
                used[q] = True
                path.append(q)
                dfs(q)
                path.pop()
                used[q] = False

        dfs(start)
        return out
''',
    ),
    problem(
        slug="plank-floor-tilings",
        title="Plank Floor Tilings",
        difficulty="HARD",
        topics=["backtracking", "dynamic-programming"],
        tags=["backtracking", "memoization", "grid", "counting"],
        statement="""
A workshop floor is a grid of cells: `.` is bare floor that must be covered, `#` is a fixed obstacle that must stay uncovered.

You have unlimited wooden planks of size `1 x 2` and `1 x 3` and may lay each one either horizontally or vertically, aligned with the grid. Planks may not overlap, may not cover obstacles and may not leave the floor.

Count the number of ways to cover **every** bare cell exactly once. Two ways are different if the set of placed planks differs (planks of the same size are interchangeable). A floor with no bare cells has exactly one way.
""",
        constraints="- `1 <= rows, cols <= 8`\n- Every row has the same length; characters are `.` or `#`.\n- The answer fits in a 64-bit integer and in the tests stays below `2^53`.",
        hints=["Always fill the first uncovered cell in row-major order: some plank must cover it, and it can only start there.", "At that cell, try 2 or 3 long planks, horizontal or vertical, if they fit.", "Many partial floors repeat. Remember the number of completions for each covered-cell pattern (a bitmask) to avoid re-exploring them."],
        editorial="Represent the covered cells (obstacles included) as a bitmask. Find the first uncovered cell; every tiling must cover it with a plank whose top-left cell it is, so try the four placements (length 2 or 3, horizontal or vertical) and recurse. Without memoization the tree is exponential, but all cells before the first uncovered one are full, so the mask is determined by the position and the 'frontier' of at most two rows beyond it; caching the count per mask makes the number of distinct states small.",
        signature=fn("countPlankFloors", [("floor", "string[]")], "long"),
        samples=[
            ([["....."]], "One row of five: 2+3 or 3+2."),
            ([["..", ".."]], "Either two horizontal planks or two vertical planks: 2 ways."),
        ],
        hidden=lambda rng: [
            [["."]],
            [["#"]],
            [["..."]],
            [["......"]],
            [["#.#", "...", "#.#"]],
            [["...", "...", "..."]],
            [["....", "....", "....", "...."]],
            [_board(rng, 5, 5, 0.08)],
            [["......", "......", "......", "......", "......", "......"]],
            [_board(rng, 7, 7, 0.05)],
            [["........"] * 6],
            [["........"] * 8],
            [_board(rng, 8, 8, 0.03)],
        ],
        reference='''
class Solution:
    def countPlankFloors(self, floor: List[str]) -> int:
        R, C = len(floor), len(floor[0])
        N = R * C
        full = (1 << N) - 1
        blocked = 0
        for r in range(R):
            for c in range(C):
                if floor[r][c] == "#":
                    blocked |= 1 << (r * C + c)
        memo = {}
        vmask = {}
        for L in (2, 3):
            vmask[L] = sum(1 << (i * C) for i in range(L))

        def go(mask):
            if mask == full:
                return 1
            got = memo.get(mask)
            if got is not None:
                return got
            inv = ~mask & full
            p = (inv & -inv).bit_length() - 1
            r, c = divmod(p, C)
            total = 0
            for L in (2, 3):
                if c + L <= C:
                    m = ((1 << L) - 1) << p
                    if not mask & m:
                        total += go(mask | m)
                if r + L <= R:
                    m = vmask[L] << p
                    if not mask & m:
                        total += go(mask | m)
            memo[mask] = total
            return total

        return go(blocked)
''',
    ),
    problem(
        slug="fewest-beacons-cover",
        title="Fewest Beacons Cover",
        difficulty="HARD",
        topics=["backtracking"],
        tags=["backtracking", "bitmask", "pruning", "set-cover"],
        statement="""
A warehouse has `rooms` rooms numbered `0..rooms-1`. There are several candidate beacon spots; `beacons[i]` lists the rooms that a beacon installed at spot `i` lights up (rooms may be lit by several beacons).

Install beacons at as few spots as possible so that **every** room is lit by at least one of them. Return that minimum number of beacons, or `-1` if even installing all of them leaves some room dark.
""",
        constraints="- `1 <= rooms <= 45`\n- `1 <= beacons.length <= 30`\n- `0 <= beacons[i].length <= rooms`; room numbers inside one list are distinct.",
        hints=["Pick any room that is still dark: one of the beacons that light it must be installed, so branch only over those.", "Choosing the dark room with the fewest candidate beacons keeps the branching low.", "Prune when `used + ceil(dark rooms / most rooms any beacon lights)` already reaches the best answer found so far. Bitmasks make the bookkeeping cheap."],
        editorial="Encode each beacon as a bitmask. First discard beacons that are subsets of another beacon, and return -1 if the union misses a room. Then search: choose the uncovered room with the fewest candidate beacons, branch on each of those beacons, and prune with the bound `used + ceil(uncovered / maxCover) >= best`. Trying every subset of up to 30 beacons (about a billion) is infeasible, but this branch-and-bound visits only a tiny fraction of the space.",
        signature=fn("fewestBeacons", [("rooms", "int"), ("beacons", "int[][]")], "int"),
        samples=[
            ([4, [[0, 1], [1, 2], [2, 3], [0, 3]]], "Beacons 0 and 2 light rooms 0,1 and 2,3."),
            ([3, [[0], [1]]], "Room 2 can never be lit."),
        ],
        hidden=lambda rng: [
            [1, [[0]]],
            [3, [[0, 1], [1, 2]]],
            [4, [[0], [1]]],
            [5, [[0, 1, 2, 3, 4], [0], [1]]],
            [10, _beacons(rng, 10, 8, 2, 4)],
            [20, _beacons(rng, 20, 15, 3, 6)],
            [30, _beacons(rng, 30, 22, 3, 7)],
            [40, _beacons(rng, 40, 28, 4, 8)],
            [45, _beacons(rng, 45, 30, 5, 9)],
            [45, _beacons(rng, 45, 30, 2, 5)],
            [36, _beacons(rng, 36, 30, 3, 6)],
        ],
        reference='''
class Solution:
    def fewestBeacons(self, rooms: int, beacons: List[List[int]]) -> int:
        full = (1 << rooms) - 1
        masks = set()
        for b in beacons:
            m = 0
            for r in b:
                m |= 1 << r
            masks.add(m)
        union = 0
        for m in masks:
            union |= m
        if union != full:
            return -1
        masks = list(masks)
        masks = [m for m in masks if not any(o != m and (m & o) == m for o in masks)]
        pc = lambda x: bin(x).count("1")
        maxc = max(pc(m) for m in masks)
        by_room = [sorted([m for m in masks if (m >> r) & 1], key=lambda x: -pc(x)) for r in range(rooms)]
        best = [len(masks)]

        def dfs(cov, used):
            if cov == full:
                if used < best[0]:
                    best[0] = used
                return
            unc = full & ~cov
            rem = pc(unc)
            if used + (rem + maxc - 1) // maxc >= best[0]:
                return
            pick, cnt = -1, 10**9
            x = unc
            while x:
                low = x & -x
                r = low.bit_length() - 1
                if len(by_room[r]) < cnt:
                    cnt, pick = len(by_room[r]), r
                x ^= low
            for m in by_room[pick]:
                dfs(cov | m, used + 1)

        dfs(0, 0)
        return best[0]
''',
    ),
]
