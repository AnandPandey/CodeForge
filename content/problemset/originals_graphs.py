"""
CodeForge original graph problems (graphs and advanced-graphs topics).
"""
from cf import problem, fn


# ---------------------------------------------------------------------------
# generators
# ---------------------------------------------------------------------------
def _relabel(rng, n, edges, flip=True):
    perm = list(range(n))
    rng.shuffle(perm)
    out = []
    for e in edges:
        a, b = perm[e[0]], perm[e[1]]
        if flip and rng.random() < 0.5:
            a, b = b, a
        out.append([a, b] + list(e[2:]))
    rng.shuffle(out)
    return out, perm


def _random_pairs(rng, n, m, loops=True):
    out = []
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if not loops and n > 1:
            while b == a:
                b = rng.randrange(n)
        out.append([a, b])
    return out


def _distinct_pairs(rng, n, m):
    seen = set()
    out = []
    while len(out) < m:
        a, b = rng.randrange(n), rng.randrange(n)
        if a == b:
            continue
        k = (min(a, b), max(a, b))
        if k in seen:
            continue
        seen.add(k)
        out.append([a, b])
    return out


def _spread_case(rng, n, m):
    return [n, _random_pairs(rng, n, m)]


def _blackout_case(rng, n, m, k, block_zero=False):
    edges = _random_pairs(rng, n, m)
    pool = list(range(1, n))
    blocked = rng.sample(pool, min(k, len(pool)))
    if block_zero:
        blocked.append(0)
    rng.shuffle(blocked)
    return [n, edges, blocked]


def _trim_cases(rng):
    cases = [[1, []], [2, [[0, 1]]]]
    # triangle + dangling path
    edges, _ = _relabel(rng, 10, [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 5], [6, 7]])
    cases.append([10, edges])
    cases.append([300, _distinct_pairs(rng, 300, 330)])
    # triangle with a very long tail: forces ~n rounds of peeling
    n = 50000
    e = [[0, 1], [1, 2], [2, 0]] + [[i - 1 if i > 3 else 2, i] for i in range(3, n)]
    edges, _ = _relabel(rng, n, e)
    cases.append([n, edges])
    # two cycles joined by a long path: nothing is peeled
    n = 30000
    half = 10
    e = [[i, (i + 1) % half] for i in range(half)]
    e += [[half + i, half + (i + 1) % half] for i in range(half)]
    path = list(range(2 * half, n))
    chain = [0] + path + [half]
    e += [[chain[i], chain[i + 1]] for i in range(len(chain) - 1)]
    edges, _ = _relabel(rng, n, e)
    cases.append([n, edges])
    n = 50000
    cases.append([n, _distinct_pairs(rng, n, 60000)])
    # a random tree: everything peels away
    e = [[i, rng.randrange(i)] for i in range(1, 20000)]
    edges, _ = _relabel(rng, 20000, e)
    cases.append([20000, edges])
    return cases


def _beacon_rand(rng, r, c, pw, nb):
    g = [[1 if rng.random() < pw else 0 for _ in range(c)] for _ in range(r)]
    for _ in range(nb):
        g[rng.randrange(r)][rng.randrange(c)] = 2
    return [g]


def _beacon_snake(r, c):
    g = [[0] * c for _ in range(r)]
    for i in range(1, r, 2):
        for j in range(c):
            g[i][j] = 1
        g[i][c - 1 if (i // 2) % 2 == 0 else 0] = 0
    g[0][0] = 2
    return [g]


def _dag_deps(rng, n, layers_spec, extra):
    """Layered DAG; single-node layers become chokepoints. Labels shuffled."""
    layers = []
    cnt = 0
    for sz in layers_spec:
        layers.append(list(range(cnt, cnt + sz)))
        cnt += sz
    edges = []
    for a, b in zip(layers, layers[1:]):
        if len(a) == 1 or len(b) == 1:
            edges += [[u, v] for u in a for v in b]
        else:
            for v in b:
                edges.append([rng.choice(a), v])
            for u in a:
                edges.append([u, rng.choice(b)])
    flat = [(i, x) for i, l in enumerate(layers) for x in l]
    for _ in range(extra):
        i, j = sorted(rng.sample(range(len(flat)), 2))
        if flat[i][0] < flat[j][0]:
            edges.append([flat[i][1], flat[j][1]])
    edges, _ = _relabel(rng, cnt, edges, False)
    return [cnt, edges]


def _layers_spec(rng, n, pchoke, wide):
    spec = []
    total = 0
    while total < n:
        sz = 1 if rng.random() < pchoke else rng.randint(2, wide)
        sz = min(sz, n - total)
        spec.append(sz)
        total += sz
    return spec


def _chokepoint_cases(rng):
    cases = [[1, []], [4, []], [2, [[1, 0]]]]
    cases.append(_dag_deps(rng, 12, [1, 3, 2, 1, 2, 1], 3))
    cases.append(_dag_deps(rng, 100, _layers_spec(rng, 100, 0.3, 6), 20))
    cases.append(_dag_deps(rng, 1500, _layers_spec(rng, 1500, 0.2, 8), 300))
    cases.append(_dag_deps(rng, 5000, _layers_spec(rng, 5000, 0.1, 30), 4000))
    # a plain chain: every task is a chokepoint
    edges, _ = _relabel(rng, 3000, [[i, i + 1] for i in range(2999)], False)
    cases.append([3000, edges])
    return cases


def _bip_case(rng, n, maxcomp, extra, break_it=False):
    ids = list(range(n))
    rng.shuffle(ids)
    edges = []
    pos = 0
    odd_pair = None
    while pos < n:
        sz = min(rng.randint(1, maxcomp), n - pos)
        comp = ids[pos:pos + sz]
        pos += sz
        side = {comp[0]: 0}
        lists = {0: [comp[0]], 1: []}
        for v in comp[1:]:
            if not lists[1]:
                s = 1
            else:
                s = rng.randint(0, 1)
            side[v] = s
            edges.append([v, rng.choice(lists[1 - s])])
            lists[s].append(v)
        for _ in range(extra * sz // 3):
            if lists[0] and lists[1]:
                edges.append([rng.choice(lists[0]), rng.choice(lists[1])])
        if odd_pair is None:
            for s in (0, 1):
                if len(lists[s]) >= 2:
                    odd_pair = [lists[s][0], lists[s][1]]
    if break_it and odd_pair:
        edges.append(odd_pair)
    rng.shuffle(edges)
    return [n, edges]


def _rival_cases(rng):
    cases = [[1, []], [4, []], [2, [[0, 0]]], [2, [[0, 1], [1, 0]]]]
    cases.append(_bip_case(rng, 30, 6, 1))
    cases.append(_bip_case(rng, 40, 8, 1, True))
    cases.append(_bip_case(rng, 500, 40, 2))
    cases.append(_bip_case(rng, 4000, 60, 3))
    cases.append(_bip_case(rng, 4000, 400, 3, True))
    cases.append(_bip_case(rng, 4000, 4000, 1))
    return cases


def _timeline_case(rng, n, m):
    return [n, _random_pairs(rng, n, m)]


def _wgraph(rng, n, m, lo, hi, connected=True):
    edges = []
    if connected:
        edges = [[i, rng.randrange(i), rng.randint(lo, hi)] for i in range(1, n)]
    edges += [[rng.randrange(n), rng.randrange(n), rng.randint(lo, hi)] for _ in range(m)]
    rng.shuffle(edges)
    return [n, edges]


def _ferry_cases(rng):
    cases = [[1, []], [2, [[0, 1, 9]]]]
    cases.append(_wgraph(rng, 12, 10, 1, 20))
    cases.append(_wgraph(rng, 300, 600, 1, 100))
    cases.append(_wgraph(rng, 2000, 1000, 1, 10000, connected=False))
    cases.append(_wgraph(rng, 30000, 30000, 1, 10000))
    # long path
    n = 30000
    cases.append([n, [[i, i + 1, 10000] for i in range(n - 1)]])
    return cases


def _bottleneck_cases(rng):
    cases = [[1, []], [3, [[0, 1, 4]]], [2, [[0, 1, 7], [0, 1, 3], [1, 1, 1]]]]
    cases.append(_wgraph(rng, 20, 30, 1, 50))
    cases.append(_wgraph(rng, 5000, 3000, 1, 10**6, connected=False))
    cases.append(_wgraph(rng, 50000, 20000, 1, 10**6))
    return cases


def _ledger_case(rng, n, m, neg_cycle=None, connected=True):
    p = [rng.randint(0, 50) for _ in range(n)]
    edges = []
    if connected:
        for v in range(1, n):
            u = rng.randrange(v)
            edges.append([u, v, rng.randint(0, 300) + p[u] - p[v]])
    for _ in range(m):
        u, v = rng.randrange(n), rng.randrange(n)
        edges.append([u, v, rng.randint(0, 300) + p[u] - p[v]])
    if neg_cycle:
        for (a, b, c) in neg_cycle:
            edges.append([a, b, c])
    rng.shuffle(edges)
    return [n, edges]


def _ledger_cases(rng):
    cases = [[1, []], [3, [[0, 1, 5]]], [2, [[0, 1, -7]]]]
    cases.append(_ledger_case(rng, 15, 25))
    # negative cycle reachable from 0 and able to reach the target
    cases.append(_ledger_case(rng, 40, 60, neg_cycle=[(3, 5, -20), (5, 3, 4), (5, 39, 1), (0, 3, 2)]))
    # negative cycle exists but cannot reach target (target is a sink only reachable from outside)
    n = 60
    base = _ledger_case(rng, n - 1, 80)
    edges = [e for e in base[1]]
    edges += [[10, 11, -30], [11, 10, 5], [0, 10, 3], [0, n - 1, 400]]
    rng.shuffle(edges)
    cases.append([n, edges])
    # negative cycle exists but is unreachable from 0
    n = 50
    base = _ledger_case(rng, n - 2, 70)
    edges = [[u, v, w] for u, v, w in base[1]]
    edges += [[n - 2, n - 1, 1000], [n - 2, n - 2, -1]]
    cases.append([n, edges])
    cases.append(_ledger_case(rng, 500, 2500))
    cases.append(_ledger_case(rng, 500, 2500, neg_cycle=[(100, 200, -500), (200, 100, 100), (200, 499, 7)]))
    cases.append(_ledger_case(rng, 400, 2600, connected=False))
    return cases


def _cactus(rng, n):
    edges = []
    cnt = 1
    cur = 0
    while cnt < n:
        sz = min(rng.randint(3, 8), n - cnt + 1)
        if sz < 3:
            edges.append([cur, cnt])
            cnt += 1
            continue
        cyc = [cur] + list(range(cnt, cnt + sz - 1))
        cnt += sz - 1
        for i in range(sz):
            edges.append([cyc[i], cyc[(i + 1) % sz]])
        cur = rng.choice(cyc[1:]) if rng.random() < 0.7 else rng.choice(cyc)
        if cnt < n and rng.random() < 0.3:
            edges.append([cur, cnt])
            cnt += 1
    return cnt, edges


def _critical_cases(rng):
    cases = [[1, []], [2, [[0, 1]]], [3, [[0, 1], [1, 2]]], [4, [[0, 1], [1, 2], [2, 0], [3, 3]]]]
    n, e = _cactus(rng, 30)
    edges, _ = _relabel(rng, n, e)
    cases.append([n, edges])
    cases.append([200, _random_pairs(rng, 200, 230)])
    cases.append([3000, _random_pairs(rng, 3000, 3200)])
    n, e = _cactus(rng, 50000)
    edges, _ = _relabel(rng, n, e)
    cases.append([n, edges])
    n = 50000
    edges, _ = _relabel(rng, n, [[i, i + 1] for i in range(n - 1)])
    cases.append([n, edges])
    cases.append([n, _random_pairs(rng, n, 60000)])
    return cases


def _seed_cases(rng):
    cases = [[1, []], [3, [[0, 0], [1, 2]]], [4, [[0, 1], [1, 2], [2, 3], [3, 0]]]]
    cases.append([30, _random_pairs(rng, 30, 35)])
    cases.append([2000, _random_pairs(rng, 2000, 1800)])
    n = 50000
    cases.append([n, _random_pairs(rng, n, 40000)])
    cases.append([n, _random_pairs(rng, n, 80000)])
    # one huge cycle plus many tails hanging from it
    e = [[i, (i + 1) % 25000] for i in range(25000)] + [[rng.randrange(25000), 25000 + i] for i in range(25000)]
    edges, _ = _relabel(rng, n, e, False)
    cases.append([n, edges])
    # long chain: only the head is a source
    edges, _ = _relabel(rng, n, [[i, i + 1] for i in range(n - 1)], False)
    cases.append([n, edges])
    return cases


PROBLEMS = [
    # ------------------------------------------------------------------ EASY
    problem(
        slug="circle-size-spread",
        title="Friend Circle Size Spread",
        difficulty="EASY",
        topics=["graphs"],
        tags=["union-find", "connected-components"],
        statement="""
A small social app has `n` members numbered `0..n-1`. Each entry `[a, b]` in `links` means members `a` and `b` are friends. Friendship spreads through chains: everyone who can be reached from you by following friendships (including you) belongs to your **circle**.

Return the size of the biggest circle minus the size of the smallest circle.
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `0 <= links.length <= 8 * 10^4`\n- `0 <= a, b < n`; `a == b` and repeated links are allowed and change nothing.",
        hints=["Every member belongs to exactly one circle, so you only need the size of each circle.", "Union-find with a size counter, or a DFS/BFS over unvisited members, works in near-linear time."],
        editorial="Compute connected component sizes with union-find (or iterative BFS) and return max minus min. Isolated members are circles of size 1. O((n + m) α(n)).",
        signature=fn("circleSizeSpread", [("n", "int"), ("links", "int[][]")], "int"),
        samples=[
            ([6, [[0, 1], [1, 2], [3, 4]]], "Circles are {0,1,2}, {3,4} and {5}: sizes 3, 2 and 1, so 3 - 1 = 2."),
            ([3, [[0, 0]]], "Everyone is alone, so the biggest and smallest circles are equal."),
        ],
        hidden=lambda rng: [
            [1, []],
            [4, [[0, 1], [1, 2], [2, 3]]],
            [5, [[2, 2], [1, 3], [3, 1]]],
            _spread_case(rng, 30, 20),
            _spread_case(rng, 2000, 1500),
            _spread_case(rng, 50000, 30000),
            _spread_case(rng, 50000, 80000),
            [50000, [[i, i + 1] for i in range(49998)]],
        ],
        reference='''
class Solution:
    def circleSizeSpread(self, n: int, links: List[List[int]]) -> int:
        parent = list(range(n))
        size = [1] * n
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for a, b in links:
            ra, rb = find(a), find(b)
            if ra != rb:
                if size[ra] < size[rb]:
                    ra, rb = rb, ra
                parent[rb] = ra
                size[ra] += size[rb]
        sizes = [size[i] for i in range(n) if find(i) == i]
        return max(sizes) - min(sizes)
''',
    ),
    problem(
        slug="blackout-reach",
        title="Blackout Reach",
        difficulty="EASY",
        topics=["graphs"],
        tags=["bfs", "dfs"],
        statement="""
A city has `n` substations `0..n-1` joined by two-way cables (`edges[i] = [u, v]`). The control room is at substation `0`.

During a storm, every substation listed in `blocked` goes dark and can no longer pass messages on (a dark substation cannot be reached or crossed). If substation `0` itself is dark, nothing works.

Return how many substations (including `0`) the control room can still reach.
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `0 <= edges.length <= 8 * 10^4`\n- `0 <= blocked.length <= n`, entries are distinct.",
        hints=["Mark blocked substations as visited before you start.", "If 0 is blocked, return 0 immediately."],
        editorial="Build adjacency lists, mark blocked nodes as visited up front and run an iterative BFS from 0, counting visited nodes. O(n + m).",
        signature=fn("reachableAfterBlackout", [("n", "int"), ("edges", "int[][]"), ("blocked", "int[]")], "int"),
        samples=[
            ([6, [[0, 1], [1, 2], [2, 3], [0, 4], [4, 5]], [2]], "Substation 2 is dark, so 3 is cut off; 0, 1, 4 and 5 remain: 4."),
            ([3, [[0, 1], [1, 2]], [0]], "The control room itself is dark."),
        ],
        hidden=lambda rng: [
            [1, [], []],
            [1, [], [0]],
            [4, [[0, 1], [1, 2], [2, 3]], []],
            [5, [[0, 0], [0, 1], [3, 4]], [1]],
            _blackout_case(rng, 40, 50, 6),
            _blackout_case(rng, 1000, 1500, 100, block_zero=True),
            _blackout_case(rng, 50000, 80000, 3000),
            [50000, [[i, i + 1] for i in range(49999)], [30000]],
        ],
        reference='''
class Solution:
    def reachableAfterBlackout(self, n: int, edges: List[List[int]], blocked: List[int]) -> int:
        seen = [False] * n
        for b in blocked:
            seen[b] = True
        if seen[0]:
            return 0
        g = [[] for _ in range(n)]
        for u, v in edges:
            g[u].append(v)
            g[v].append(u)
        seen[0] = True
        stack = [0]
        cnt = 1
        while stack:
            u = stack.pop()
            for w in g[u]:
                if not seen[w]:
                    seen[w] = True
                    cnt += 1
                    stack.append(w)
        return cnt
''',
    ),
    problem(
        slug="tightest-bottleneck-route",
        title="Tightest Bottleneck Route",
        difficulty="EASY",
        topics=["advanced-graphs"],
        tags=["minimum-spanning-tree", "union-find"],
        statement="""
A cargo convoy must drive from depot `0` to depot `n - 1`. Each `[u, v, w]` in `roads` is a two-way road, and `w` is the height clearance that road requires. A route is any walk along roads, and its *demand* is the largest `w` among the roads it uses.

Return the smallest demand over all routes from `0` to `n - 1`. If the depots are not connected return `-1`. If `n == 1` the convoy is already there, so return `0`.
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `0 <= roads.length <= 8 * 10^4`\n- `1 <= w <= 10^6`\n- Parallel roads and `u == v` are allowed.",
        hints=["Think of adding roads from cheapest to most demanding.", "The answer is the weight of the road that first makes 0 and n-1 connected (union-find)."],
        editorial="Sort roads by `w` and union their endpoints (Kruskal style). The first road after which `0` and `n-1` share a root gives the minimum possible maximum edge. If it never happens return -1. O(m log m).",
        signature=fn("tightestRoute", [("n", "int"), ("roads", "int[][]")], "int"),
        samples=[
            ([4, [[0, 1, 5], [1, 3, 2], [0, 2, 3], [2, 3, 4]]], "Route 0-1-3 needs 5, route 0-2-3 needs 4; the best demand is 4."),
            ([3, [[0, 1, 1]]], "Depot 2 can never be reached."),
        ],
        hidden=lambda rng: _bottleneck_cases(rng),
        reference='''
class Solution:
    def tightestRoute(self, n: int, roads: List[List[int]]) -> int:
        if n == 1:
            return 0
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for u, v, w in sorted(roads, key=lambda e: e[2]):
            a, b = find(u), find(v)
            if a != b:
                parent[a] = b
                if find(0) == find(n - 1):
                    return w
        return -1
''',
    ),
    # ---------------------------------------------------------------- MEDIUM
    problem(
        slug="trim-dead-end-roads",
        title="Trim the Dead-End Roads",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["bfs", "degree", "peeling"],
        statement="""
A town has `n` junctions `0..n-1` and two-way roads `roads[i] = [u, v]` (no repeated roads, no road from a junction to itself).

The council repeatedly closes any junction that has **at most one** open road attached to it, together with that road. Closing one junction can create new dead ends, so this goes on until every remaining junction has two or more open roads (or none remain).

Return how many junctions are left at the end.
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `0 <= roads.length <= 10^5`\n- No duplicate roads and no self-loops.",
        hints=["Keep a degree counter for each junction and a queue of junctions whose degree is at most 1.", "When a junction is closed, decrease the degree of its still-open neighbour; it may join the queue.", "Scanning all junctions again and again is too slow when a long tail has to be peeled one step at a time."],
        editorial="Peeling: push every node with degree <= 1 into a queue; pop a node, mark it removed and decrement the degree of its unremoved neighbours, enqueueing them when their degree drops to 1. The nodes never removed are the answer (the 2-core). O(n + m).",
        signature=fn("remainingJunctions", [("n", "int"), ("roads", "int[][]")], "int"),
        samples=[
            ([6, [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4]]], "Junction 5 is isolated, then 4 and 3 peel off; the triangle 0-1-2 stays: 3."),
            ([4, [[0, 1], [1, 2], [2, 3]]], "A path peels away completely from both ends."),
        ],
        hidden=lambda rng: _trim_cases(rng),
        reference='''
class Solution:
    def remainingJunctions(self, n: int, roads: List[List[int]]) -> int:
        g = [[] for _ in range(n)]
        for u, v in roads:
            g[u].append(v)
            g[v].append(u)
        deg = [len(x) for x in g]
        removed = [False] * n
        q = deque(i for i in range(n) if deg[i] <= 1)
        for i in q:
            removed[i] = True
        cnt = len(q)
        while q:
            u = q.popleft()
            for w in g[u]:
                if not removed[w]:
                    deg[w] -= 1
                    if deg[w] <= 1:
                        removed[w] = True
                        cnt += 1
                        q.append(w)
        return n - cnt
''',
    ),
    problem(
        slug="beacon-distance-total",
        title="Beacon Distance Total",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["bfs", "grid", "multi-source"],
        statement="""
A rectangular map is a grid where `0` is open ground, `1` is a wall and `2` is a signal beacon. You can walk between orthogonally adjacent cells that are not walls (beacons are walkable too).

For every open-ground cell (`0`) that can reach at least one beacon, take the number of steps to its **nearest** beacon. Return the sum of those distances. Open cells that cannot reach any beacon contribute nothing; beacons and walls contribute nothing either.
""",
        constraints="- `1 <= rows, cols <= 400`\n- Each cell is `0`, `1` or `2`.\n- The answer can exceed 32 bits.",
        hints=["Do not search separately from every open cell.", "Start one breadth-first search with all beacons in the queue at distance 0."],
        editorial="Multi-source BFS: enqueue every beacon at distance 0, expand over non-wall cells, and add each newly discovered open cell's distance to a running total. Cells never discovered are unreachable. O(rows * cols).",
        signature=fn("beaconDistanceTotal", [("grid", "int[][]")], "long"),
        samples=[
            ([[[2, 0, 0], [0, 1, 0], [0, 0, 0]]], "Distances: 1, 2, 1, 3, 2, 3, 4 add up to 16."),
            ([[[2, 1, 0]]], "The open cell is walled off from the beacon, so nothing is counted."),
        ],
        hidden=lambda rng: [
            [[[0]]],
            [[[2]]],
            [[[0, 0, 1, 0]]],
            _beacon_rand(rng, 6, 7, 0.25, 2),
            _beacon_rand(rng, 40, 40, 0.3, 0),
            _beacon_rand(rng, 150, 200, 0.25, 5),
            _beacon_rand(rng, 400, 400, 0.2, 3),
            _beacon_snake(399, 400),
            _beacon_rand(rng, 400, 400, 0.0, 1),
        ],
        reference='''
class Solution:
    def beaconDistanceTotal(self, grid: List[List[int]]) -> int:
        r, c = len(grid), len(grid[0])
        dist = [[-1] * c for _ in range(r)]
        q = deque()
        for i in range(r):
            for j in range(c):
                if grid[i][j] == 2:
                    dist[i][j] = 0
                    q.append((i, j))
        total = 0
        while q:
            i, j = q.popleft()
            d = dist[i][j] + 1
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < r and 0 <= b < c and grid[a][b] != 1 and dist[a][b] < 0:
                    dist[a][b] = d
                    total += d
                    q.append((a, b))
        return total
''',
    ),
    problem(
        slug="largest-circle-timeline",
        title="Largest Circle Timeline",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["union-find", "offline"],
        statement="""
`n` members start with no friendships. On day `i` (0-indexed) the pair `links[i] = [a, b]` becomes friends. Friendship is transitive through chains, so members connected by a chain of friendships form a circle.

Return an array `ans` of length `links.length` where `ans[i]` is the size of the **largest circle** at the end of day `i`.
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `0 <= links.length <= 5 * 10^4`\n- `a == b` and repeated pairs are allowed.",
        hints=["The largest circle size never decreases, so you only need to update it on merges.", "Union-find with component sizes gives the new size at every merge."],
        editorial="Union-find with sizes; keep a running maximum, updated whenever two different roots are merged. Record the maximum after each link. O(m α(n)).",
        signature=fn("largestCircleTimeline", [("n", "int"), ("links", "int[][]")], "int[]"),
        samples=[
            ([5, [[0, 1], [2, 3], [1, 0], [1, 3], [4, 4]]], "After day 3 members 0,1,2,3 form one circle: sizes 2, 2, 2, 4, 4."),
            ([3, []], "No days, so the answer is empty."),
        ],
        hidden=lambda rng: [
            [1, [[0, 0]]],
            [2, [[0, 1], [1, 0]]],
            [6, [[0, 1], [2, 3], [4, 5], [1, 2], [3, 4]]],
            _timeline_case(rng, 40, 30),
            _timeline_case(rng, 5000, 4000),
            _timeline_case(rng, 50000, 50000),
            [50000, [[i, i + 1] for i in range(49999)]],
        ],
        reference='''
class Solution:
    def largestCircleTimeline(self, n: int, links: List[List[int]]) -> List[int]:
        parent = list(range(n))
        size = [1] * n
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        best = 1
        out = []
        for a, b in links:
            ra, rb = find(a), find(b)
            if ra != rb:
                if size[ra] < size[rb]:
                    ra, rb = rb, ra
                parent[rb] = ra
                size[ra] += size[rb]
                if size[ra] > best:
                    best = size[ra]
            out.append(best)
        return out
''',
    ),
    problem(
        slug="one-free-ferry",
        title="One Free Ferry",
        difficulty="MEDIUM",
        topics=["advanced-graphs"],
        tags=["dijkstra", "shortest-path", "state-graph"],
        statement="""
A traveller goes from harbour `0` to harbour `n - 1`. Every `[u, v, fare]` in `routes` is a two-way ferry with the given fare. The traveller holds a single voucher that makes **one** ferry ride (any one ride, used once) cost nothing; they may also choose not to use it.

Return the minimum total fare from `0` to `n - 1`, or `-1` if the harbours are not connected. If `n == 1` the answer is `0`.
""",
        constraints="- `1 <= n <= 3 * 10^4`\n- `0 <= routes.length <= 6 * 10^4`\n- `1 <= fare <= 10^4`",
        hints=["Plain Dijkstra does not know whether the voucher has been spent yet.", "Either track (harbour, voucherUsed) as the state, or run Dijkstra from both ends and try every route as the free one."],
        editorial="Run Dijkstra from harbour 0 (`d0`) and from harbour n-1 (`d1`). The answer is the minimum of `d0[n-1]` and, over every route `(u, v)` in both directions, `d0[u] + d1[v]` (the free ride is that route). Unreachable gives -1. O((n + m) log n).",
        signature=fn("cheapestWithVoucher", [("n", "int"), ("routes", "int[][]")], "int"),
        samples=[
            ([4, [[0, 1, 5], [1, 2, 6], [2, 3, 4], [0, 2, 9]]], "Take 0-2 for free (voucher) and pay 4 for 2-3: total 4."),
            ([3, [[0, 1, 7]]], "Harbour 2 is unreachable."),
        ],
        hidden=lambda rng: _ferry_cases(rng),
        reference='''
class Solution:
    def cheapestWithVoucher(self, n: int, routes: List[List[int]]) -> int:
        if n == 1:
            return 0
        g = [[] for _ in range(n)]
        for u, v, w in routes:
            g[u].append((v, w))
            g[v].append((u, w))
        INF = float("inf")
        def dijkstra(s):
            d = [INF] * n
            d[s] = 0
            h = [(0, s)]
            while h:
                du, u = heapq.heappop(h)
                if du > d[u]:
                    continue
                for v, w in g[u]:
                    nd = du + w
                    if nd < d[v]:
                        d[v] = nd
                        heapq.heappush(h, (nd, v))
            return d
        d0 = dijkstra(0)
        d1 = dijkstra(n - 1)
        best = d0[n - 1]
        for u, v, w in routes:
            best = min(best, d0[u] + d1[v], d0[v] + d1[u])
        return -1 if best == INF else int(best)
''',
    ),
    problem(
        slug="ledger-route-drift",
        title="Ledger Route Drift",
        difficulty="MEDIUM",
        topics=["advanced-graphs"],
        tags=["bellman-ford", "negative-cycle", "shortest-path"],
        statement="""
Money moves between `n` accounts `0..n-1`. Each `[u, v, w]` in `flows` is a one-way transfer from `u` to `v` whose net cost is `w`; a negative `w` means the transfer pays you a rebate. You may reuse transfers any number of times.

Find the cheapest total cost of getting from account `0` to account `n - 1`, with these special results:

- If account `n - 1` cannot be reached from `0`, return `1000000000`.
- If some negative-cost cycle can be reached from `0` **and** account `n - 1` can be reached from that cycle (so the cost can be pushed down forever), return `-1000000000`.
- A negative self-loop is a negative cycle. When `n == 1` the start and the target coincide, so the answer is `0` unless such a loop makes it `-1000000000`.
""",
        constraints="- `1 <= n <= 500`\n- `0 <= flows.length <= 3000`\n- `-1000 <= w <= 1000`; self-loops and parallel flows are allowed.\n- If no negative cycle matters, the true cheapest cost has absolute value below 10^8.",
        hints=["Dijkstra fails with negative weights; use Bellman-Ford.", "After n-1 rounds of relaxation, any node that still improves in round n is influenced by a negative cycle.", "Check whether such a node can reach account n-1 by searching the reversed graph."],
        editorial="Bellman-Ford from account 0 for n rounds. Collect nodes that still relax in round n; if any of them can reach n-1 (reverse BFS from n-1) the answer is -10^9. Otherwise return dist[n-1], or 10^9 if it is still infinite. O(n m).",
        signature=fn("cheapestLedgerRoute", [("n", "int"), ("flows", "int[][]")], "int"),
        samples=[
            ([4, [[0, 1, 4], [1, 3, -2], [0, 2, 1], [2, 3, 5], [0, 3, 3]]], "0 -> 1 -> 3 costs 4 - 2 = 2, cheaper than 3 or 6."),
            ([3, [[0, 1, 2], [1, 2, -3], [2, 1, 1]]], "The cycle 1 -> 2 -> 1 costs -2 each lap and leads to account 2, so the cost is unbounded below."),
        ],
        hidden=lambda rng: _ledger_cases(rng),
        reference='''
class Solution:
    def cheapestLedgerRoute(self, n: int, flows: List[List[int]]) -> int:
        INF = float("inf")
        dist = [INF] * n
        dist[0] = 0
        updated = []
        for rnd in range(n):
            updated = []
            for u, v, w in flows:
                if dist[u] != INF and dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    updated.append(v)
            if not updated:
                break
        if updated:
            rev = [[] for _ in range(n)]
            for u, v, w in flows:
                rev[v].append(u)
            can = [False] * n
            can[n - 1] = True
            stack = [n - 1]
            while stack:
                x = stack.pop()
                for y in rev[x]:
                    if not can[y]:
                        can[y] = True
                        stack.append(y)
            if any(can[v] for v in updated):
                return -1000000000
        return 1000000000 if dist[n - 1] == INF else int(dist[n - 1])
''',
    ),
    problem(
        slug="minimum-seed-posts",
        title="Minimum Seed Posts",
        difficulty="MEDIUM",
        topics=["advanced-graphs", "graphs"],
        tags=["strongly-connected-components", "tarjan"],
        statement="""
On a micro-blogging site, `n` accounts `0..n-1` are linked by follow relations: `follows[i] = [a, b]` means that whenever `a` posts something, `b` sees it and may repost it, so content spreads from `a` to `b`.

A campaign wants every account to eventually see a message. It will plant the message as an original post from a chosen set of accounts and let reposts do the rest.

Return the minimum number of accounts that must be chosen so that every account is reached (an account that is chosen counts as reached).
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `0 <= follows.length <= 10^5`\n- Self-loops and repeated pairs are allowed.",
        hints=["Accounts that can reach each other are interchangeable: group them into strongly connected components.", "Only groups that nobody outside the group points into need a seed."],
        editorial="Compute strongly connected components (iterative Tarjan or Kosaraju). In the condensation DAG each component with in-degree 0 must contain a seed and one seed per such component suffices. The answer is the number of source components. O(n + m).",
        signature=fn("minSeedAccounts", [("n", "int"), ("follows", "int[][]")], "int"),
        samples=[
            ([5, [[0, 1], [1, 0], [1, 2], [3, 2], [4, 3]]], "Groups: {0,1}, {2}, {3}, {4}. Groups {0,1} and {4} have no incoming links from elsewhere: 2 seeds."),
            ([3, []], "Nobody follows anybody: every account must be a seed."),
        ],
        hidden=lambda rng: _seed_cases(rng),
        reference='''
class Solution:
    def minSeedAccounts(self, n: int, follows: List[List[int]]) -> int:
        g = [[] for _ in range(n)]
        for a, b in follows:
            g[a].append(b)
        index = [-1] * n
        low = [0] * n
        on = [False] * n
        comp = [-1] * n
        st = []
        counter = 0
        ncomp = 0
        for s in range(n):
            if index[s] != -1:
                continue
            work = [(s, 0)]
            index[s] = low[s] = counter
            counter += 1
            st.append(s)
            on[s] = True
            while work:
                u, i = work[-1]
                if i < len(g[u]):
                    work[-1] = (u, i + 1)
                    v = g[u][i]
                    if index[v] == -1:
                        index[v] = low[v] = counter
                        counter += 1
                        st.append(v)
                        on[v] = True
                        work.append((v, 0))
                    elif on[v]:
                        if index[v] < low[u]:
                            low[u] = index[v]
                else:
                    work.pop()
                    if work:
                        p = work[-1][0]
                        if low[u] < low[p]:
                            low[p] = low[u]
                    if low[u] == index[u]:
                        while True:
                            x = st.pop()
                            on[x] = False
                            comp[x] = ncomp
                            if x == u:
                                break
                        ncomp += 1
        has_in = [False] * ncomp
        for a, b in follows:
            if comp[a] != comp[b]:
                has_in[comp[b]] = True
        return has_in.count(False)
''',
    ),
    # ------------------------------------------------------------------ HARD
    problem(
        slug="chokepoint-tasks",
        title="Chokepoint Tasks",
        difficulty="HARD",
        topics=["graphs"],
        tags=["dag", "topological-sort", "bitset", "reachability"],
        statement="""
A project has `n` tasks `0..n-1`. Each `[a, b]` in `deps` means task `a` must finish before task `b` can start. The dependencies contain no cycles. Task `x` **precedes** task `y` if `y` can be reached from `x` by following dependencies (through any number of steps).

A task is a **chokepoint** if it is ordered relative to every other task: for each other task `y`, either `x` precedes `y` or `y` precedes `x`.

Return how many tasks are chokepoints.
""",
        constraints="- `1 <= n <= 5000`\n- `0 <= deps.length <= 30000`\n- The graph is acyclic; repeated pairs may appear.",
        hints=["A task is a chokepoint exactly when (number of tasks it precedes) + (number of tasks that precede it) = n - 1.", "Running a search from every task is too slow at the top of the range; reuse work along a topological order.", "Python integers make handy bitsets: the set of descendants of u is the OR of (descendants of v | bit v) over its direct successors."],
        editorial="Process nodes in reverse topological order computing descendant bitsets; process in forward order over reversed edges to get ancestor bitsets (or count ancestors as the number of nodes whose descendant set contains u). A node is a chokepoint iff popcount(desc) + popcount(anc) == n - 1. Each bitset OR is n/64 word operations, so the total is O((n + m) n / 64).",
        signature=fn("countChokepoints", [("n", "int"), ("deps", "int[][]")], "int"),
        samples=[
            ([5, [[0, 1], [0, 2], [1, 3], [2, 3], [3, 4]]], "Tasks 0, 3 and 4 are ordered against everyone; 1 and 2 are unordered relative to each other: 3."),
            ([3, []], "With no dependencies nobody is ordered against anybody."),
        ],
        hidden=lambda rng: _chokepoint_cases(rng),
        time_limit_ms=4000,
        reference='''
class Solution:
    def countChokepoints(self, n: int, deps: List[List[int]]) -> int:
        succ = [[] for _ in range(n)]
        pred = [[] for _ in range(n)]
        indeg = [0] * n
        for a, b in deps:
            succ[a].append(b)
            pred[b].append(a)
            indeg[b] += 1
        order = [i for i in range(n) if indeg[i] == 0]
        for u in order:
            for v in succ[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    order.append(v)
        desc = [0] * n
        for u in reversed(order):
            m = 0
            for v in succ[u]:
                m |= desc[v] | (1 << v)
            desc[u] = m
        anc = [0] * n
        for u in order:
            m = 0
            for v in pred[u]:
                m |= anc[v] | (1 << v)
            anc[u] = m
        cnt = 0
        for u in range(n):
            if bin(desc[u]).count("1") + bin(anc[u]).count("1") == n - 1:
                cnt += 1
        return cnt
''',
    ),
    problem(
        slug="balanced-rival-teams",
        title="Balanced Rival Teams",
        difficulty="HARD",
        topics=["graphs"],
        tags=["bipartite", "subset-sum", "bitset"],
        statement="""
`n` players `0..n-1` must be split into two teams (either team may be empty). Each `[a, b]` in `rivalries` names two players who refuse to be on the same team.

Among all valid splits, find the smallest possible size of the **larger** team. If no valid split exists (for example, a player is a rival of themself, or the rivalries form an odd cycle) return `-1`.
""",
        constraints="- `1 <= n <= 4000`\n- `0 <= rivalries.length <= 20000`\n- `a == b` and repeated pairs may appear.",
        hints=["Within one group of connected rivals, the split is forced up to swapping the two sides: 2-colour it with BFS.", "Each group then offers two choices for how many members go to team A: its colour-0 count or its colour-1 count.", "Which totals can team A reach? That is a subset-sum style question; a Python integer works as a bitset."],
        editorial="2-colour each component by BFS; any conflict (including a self-loop) means -1. Component i has colour counts (x_i, y_i) and contributes x_i or y_i to team A. Keep a bitset of reachable team-A sizes: `bits = (bits << x) | (bits << y)`. Among reachable sizes s, minimise max(s, n - s). O(n + m + c n / 64).",
        signature=fn("smallestLargerTeam", [("n", "int"), ("rivalries", "int[][]")], "int"),
        samples=[
            ([5, [[0, 1], [1, 2], [3, 4]]], "Group {0,2} vs {1} and group {3} vs {4}: best split sizes are 3 and 2, so the larger team has 3."),
            ([3, [[0, 1], [1, 2], [2, 0]]], "Three mutual rivals cannot be split in two teams."),
        ],
        hidden=lambda rng: _rival_cases(rng),
        reference='''
class Solution:
    def smallestLargerTeam(self, n: int, rivalries: List[List[int]]) -> int:
        g = [[] for _ in range(n)]
        for a, b in rivalries:
            if a == b:
                return -1
            g[a].append(b)
            g[b].append(a)
        color = [-1] * n
        bits = 1
        for s in range(n):
            if color[s] != -1:
                continue
            color[s] = 0
            cnt = [1, 0]
            stack = [s]
            while stack:
                u = stack.pop()
                for v in g[u]:
                    if color[v] == -1:
                        color[v] = 1 - color[u]
                        cnt[color[v]] += 1
                        stack.append(v)
                    elif color[v] == color[u]:
                        return -1
            bits = (bits << cnt[0]) | (bits << cnt[1])
        best = n
        for s in range(n + 1):
            if (bits >> s) & 1:
                best = min(best, max(s, n - s))
        return best
''',
    ),
    problem(
        slug="critical-junction-count",
        title="Critical Junction Count",
        difficulty="HARD",
        topics=["advanced-graphs"],
        tags=["articulation-points", "dfs", "low-link"],
        statement="""
A road network has `n` junctions `0..n-1` and two-way roads `roads[i] = [u, v]`; the network may be split into several disconnected regions.

A junction is **critical** if closing it (removing the junction together with all roads touching it) increases the number of connected regions of the network, counting the remaining junctions only.

Return how many junctions are critical.
""",
        constraints="- `1 <= n <= 5 * 10^4`\n- `0 <= roads.length <= 10^5`\n- Repeated roads and self-loops are allowed.",
        hints=["Use a DFS that records discovery time and the lowest discovery time reachable from each subtree.", "A non-root node is critical if some child subtree cannot climb above it; a root is critical if it has two or more DFS children.", "The network can be a single path of 5 * 10^4 junctions, so recursion will overflow: use an explicit stack."],
        editorial="Iterative DFS computing `disc` and `low`. For a non-root u, if some DFS child v has `low[v] >= disc[u]` then u is critical. A DFS root is critical when it has at least two DFS children. Run from every unvisited node to cover all regions. O(n + m).",
        signature=fn("countCriticalJunctions", [("n", "int"), ("roads", "int[][]")], "int"),
        samples=[
            ([6, [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 5]]], "Closing 2, 3 or 4 splits off part of the network, so 3 junctions are critical."),
            ([3, [[0, 1], [1, 2], [2, 0]]], "A triangle survives the loss of any junction."),
        ],
        hidden=lambda rng: _critical_cases(rng),
        reference='''
class Solution:
    def countCriticalJunctions(self, n: int, roads: List[List[int]]) -> int:
        g = [[] for _ in range(n)]
        for u, v in roads:
            if u != v:
                g[u].append(v)
                g[v].append(u)
        disc = [-1] * n
        low = [0] * n
        crit = [False] * n
        timer = 0
        for s in range(n):
            if disc[s] != -1:
                continue
            disc[s] = low[s] = timer
            timer += 1
            children = 0
            work = [(s, -1, 0)]
            while work:
                u, p, i = work.pop()
                if i < len(g[u]):
                    work.append((u, p, i + 1))
                    v = g[u][i]
                    if disc[v] == -1:
                        disc[v] = low[v] = timer
                        timer += 1
                        if u == s:
                            children += 1
                        work.append((v, u, 0))
                    elif disc[v] < low[u]:
                        low[u] = disc[v]
                else:
                    if p != -1:
                        if low[u] < low[p]:
                            low[p] = low[u]
                        if p != s and low[u] >= disc[p]:
                            crit[p] = True
            if children >= 2:
                crit[s] = True
        return sum(crit)
''',
    ),
]
