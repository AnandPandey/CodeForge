"""
NeetCode 150: Graphs and Advanced Graphs.

Statements are original CodeForge writing; the problems themselves are the
well-known tasks listed in the NeetCode 150 (metadata: content/vendor, MIT).
"""
from cf import problem, fn, ints, word

INF = 2147483647


# ---------------------------------------------------------------------------
# Grid generators
# ---------------------------------------------------------------------------
def _bgrid(rng, r, c, p, one, zero):
    """r x c grid where each cell is `one` with probability p, else `zero`."""
    return [[one if rng.random() < p else zero for _ in range(c)] for _ in range(r)]


def _snake(r, c, one, zero):
    """Winding corridor of `one` cells: full rows joined at alternating ends."""
    g = [[zero] * c for _ in range(r)]
    for i in range(r):
        if i % 2 == 0:
            g[i] = [one] * c
        else:
            g[i][c - 1 if (i // 2) % 2 == 0 else 0] = one
    return g


def _checker(r, c, one, zero):
    return [[one if (i + j) % 2 == 0 else zero for j in range(c)] for i in range(r)]


# ---------------------------------------------------------------------------
# Graph generators
# ---------------------------------------------------------------------------
def _dag(rng, n, m, chain=0):
    """Prerequisite pairs [a, b] (b before a) of a random DAG on n nodes with m edges.
    If chain > 1, the first `chain` nodes of the hidden order form a path. Returns (pairs, order)."""
    order = list(range(n))
    rng.shuffle(order)
    edges = set()
    for i in range(1, min(chain, n)):
        edges.add((order[i], order[i - 1]))
    while len(edges) < m:
        i, j = sorted(rng.sample(range(n), 2))
        edges.add((order[j], order[i]))
    pairs = [list(e) for e in edges]
    rng.shuffle(pairs)
    return pairs, order


def _with_cycle(rng, n, m, chain):
    pairs, order = _dag(rng, n, m - 1, chain)
    pairs.insert(rng.randrange(len(pairs) + 1), [order[0], order[chain - 1]])
    return pairs


def _tree_edges(rng, n, star=False, path=False):
    perm = list(range(n))
    rng.shuffle(perm)
    edges = []
    for v in range(1, n):
        p = 0 if star else (v - 1 if path else rng.randrange(v))
        a, b = perm[p], perm[v]
        edges.append([a, b] if rng.random() < 0.5 else [b, a])
    rng.shuffle(edges)
    return edges


def _random_edges(rng, n, m):
    edges = set()
    while len(edges) < m:
        a, b = rng.sample(range(n), 2)
        if (b, a) not in edges:
            edges.add((a, b))
    out = [list(e) for e in edges]
    rng.shuffle(out)
    return out


def _redundant(rng, n, path=False):
    """Tree on 1..n plus one extra edge, as sorted [a, b] pairs in random order."""
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    edges = set()
    for v in range(1, n):
        p = v - 1 if path else rng.randrange(v)
        edges.add(tuple(sorted((perm[p], perm[v]))))
    while True:
        e = tuple(sorted(rng.sample(perm, 2)))
        if e not in edges:
            break
    if path:
        e = tuple(sorted((perm[0], perm[-1])))
    out = [list(x) for x in edges] + [list(e)]
    rng.shuffle(out)
    return out


def _weighted_directed(rng, n, m, lo, hi, base=0):
    pairs = set()
    while len(pairs) < m:
        a, b = rng.sample(range(base, base + n), 2)
        pairs.add((a, b))
    out = [[a, b, rng.randint(lo, hi)] for a, b in pairs]
    rng.shuffle(out)
    return out


# ---------------------------------------------------------------------------
# Per-problem case generators
# ---------------------------------------------------------------------------
def _islands_cases(rng):
    return [
        [[["0"]]],
        [[["1"]]],
        [_bgrid(rng, 1, 300, 0.5, "1", "0")],
        [_bgrid(rng, 300, 1, 0.5, "1", "0")],
        [_checker(100, 100, "1", "0")],
        [_bgrid(rng, 300, 300, 0.5, "1", "0")],
        [_bgrid(rng, 300, 300, 0.3, "1", "0")],
        [[["1"] * 300 for _ in range(300)]],
        [[["0"] * 300 for _ in range(300)]],
        [_snake(299, 300, "1", "0")],
    ]


def _area_cases(rng):
    return [
        [[[0]]],
        [[[1]]],
        [[[0] * 50 for _ in range(50)]],
        [[[1] * 50 for _ in range(50)]],
        [_checker(50, 50, 1, 0)],
        [_bgrid(rng, 50, 50, 0.5, 1, 0)],
        [_bgrid(rng, 50, 50, 0.6, 1, 0)],
        [_bgrid(rng, 1, 50, 0.7, 1, 0)],
        [_snake(49, 50, 1, 0)],
        [_bgrid(rng, 13, 37, 0.45, 1, 0)],
    ]


def _pacific_cases(rng):
    def pyramid(m, n, up=True):
        g = [[min(i, m - 1 - i, j, n - 1 - j) * 1000 for j in range(n)] for i in range(m)]
        return g if up else [[100000 - v for v in row] for row in g]

    return [
        [[[7]]],
        [[ints(rng, 200, 0, 100000)]],
        [[[v] for v in ints(rng, 200, 0, 100000)]],
        [[[5] * 200 for _ in range(200)]],
        [[ints(rng, 200, 0, 100000) for _ in range(200)]],
        [[ints(rng, 200, 0, 3) for _ in range(200)]],
        [pyramid(200, 200, True)],
        [pyramid(200, 200, False)],
        [[[i * 3 + j * 2 + rng.randint(0, 4) for j in range(150)] for i in range(180)]],
        [[ints(rng, 9, 0, 9) for _ in range(6)]],
    ]


def _surrounded_cases(rng):
    framed = [["X"] * 200] + [["X"] + ["O"] * 198 + ["X"] for _ in range(198)] + [["X"] * 200]
    snake = _snake(199, 200, "O", "X")
    # close the snake's border cells except the very first one so the whole corridor stays connected to the edge
    for i in range(199):
        for j in range(200):
            if (i in (0, 198) or j in (0, 199)) and (i, j) != (0, 0):
                snake[i][j] = "X"
    return [
        [[["X"]]],
        [[["O"]]],
        [[["O", "O"], ["O", "O"]]],
        [_bgrid(rng, 1, 200, 0.5, "O", "X")],
        [_bgrid(rng, 200, 200, 0.5, "O", "X")],
        [_bgrid(rng, 200, 200, 0.3, "O", "X")],
        [[["O"] * 200 for _ in range(200)]],
        [framed],
        [snake],
        [_bgrid(rng, 7, 9, 0.5, "O", "X")],
    ]


def _rotting_cases(rng):
    full = [[1] * 10 for _ in range(10)]
    full[0][0] = 2
    corridor = _snake(9, 10, 1, 0)
    corridor[0][0] = 2
    def rand(p_empty, p_rot):
        return [[0 if (x := rng.random()) < p_empty else (2 if x < p_empty + p_rot else 1) for _ in range(10)] for _ in range(10)]
    return [
        [[[0]]],
        [[[1]]],
        [[[2]]],
        [[[2, 0, 1]]],
        [full],
        [corridor],
        [rand(0.1, 0.05)],
        [rand(0.3, 0.1)],
        [rand(0.0, 0.02)],
        [[[0, 0], [0, 0]]],
    ]


def _gates_cases(rng):
    def rand(m, n, p_wall, p_gate):
        return [[-1 if (x := rng.random()) < p_wall else (0 if x < p_wall + p_gate else INF) for _ in range(n)] for _ in range(m)]
    corner = [[INF] * 250 for _ in range(250)]
    corner[0][0] = 0
    corridor = _snake(249, 250, INF, -1)
    corridor[0][0] = 0
    return [
        [[[-1]]],
        [[[0]]],
        [[[INF]]],
        [rand(250, 250, 0.2, 0.1)],
        [rand(250, 250, 0.1, 0.3)],
        [corner],
        [corridor],
        [rand(250, 250, 0.3, 0.0)],
        [rand(1, 250, 0.1, 0.05)],
        [rand(6, 8, 0.25, 0.1)],
    ]


def _course_cases(rng):
    return [
        [1, []],
        [2, [[0, 1], [1, 0]]],
        [3, []],
        [2000, _dag(rng, 2000, 5000)[0]],
        [2000, _with_cycle(rng, 2000, 5000, 300)],
        [2000, _dag(rng, 2000, 1999, chain=2000)[0]],
        [2000, _with_cycle(rng, 2000, 2000, 2000)],
        [2000, []],
        [50, _dag(rng, 50, 400)[0]],
        [50, _with_cycle(rng, 50, 100, 5)],
    ]


def _ladder_case(rng, length, alphabet, steps, noise):
    begin = word(rng, length, alphabet)
    used, path, cur, tries = {begin}, [], begin, 0
    while len(path) < steps and tries < 100000:
        tries += 1
        i = rng.randrange(length)
        nxt = cur[:i] + rng.choice(alphabet) + cur[i + 1:]
        if nxt not in used:
            used.add(nxt)
            path.append(nxt)
            cur = nxt
    words = list(path)
    while len(words) < len(path) + noise:
        w = word(rng, length, alphabet)
        if w not in used:
            used.add(w)
            words.append(w)
    rng.shuffle(words)
    return [begin, path[-1], words]


def _ladder_cases(rng):
    dense = rng.sample(sorted({word(rng, 8, "abc") for _ in range(20000)}), 5000)
    begin = word(rng, 8, "abc")
    end = rng.choice([w for w in dense if w != begin])
    isolated = [word(rng, 10, "abcdefghijklmnopqrstuvwxyz") for _ in range(4999)] + ["zzzzzzzzzz"]
    return [
        ["a", "b", ["b"]],
        ["a", "c", ["a", "b"]],
        ["hot", "dog", ["hot", "dot", "dog"]],
        _ladder_case(rng, 10, "ab", 600, 0),
        _ladder_case(rng, 10, "abcde", 1500, 3500),
        _ladder_case(rng, 5, "abcdefghijklmnopqrstuvwxyz", 300, 4700),
        [begin, end, dense],
        ["aaaaaaaaaa", "zzzzzzzzzz", list(dict.fromkeys(isolated))],
        ["abcd", "dcba", ["abce", "abcf", "dcbb"]],
    ]


def _airports(rng, k):
    names = {"JFK"}
    while len(names) < k:
        names.add(word(rng, 3, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    return sorted(names)


def _itinerary(rng, k, t):
    ports = _airports(rng, k)
    cur, tickets = "JFK", []
    for _ in range(t):
        nxt = rng.choice([a for a in ports if a != cur])
        tickets.append([cur, nxt])
        cur = nxt
    rng.shuffle(tickets)
    return [tickets]


def _itinerary_cases(rng):
    return [
        [[["JFK", "LAX"]]],
        [[["JFK", "AAA"], ["JFK", "BBB"], ["BBB", "JFK"]]],
        [[["JFK", "SFO"], ["SFO", "JFK"], ["JFK", "SFO"], ["SFO", "JFK"]]],
        _itinerary(rng, 3, 20),
        _itinerary(rng, 5, 100),
        _itinerary(rng, 10, 300),
        _itinerary(rng, 2, 300),
        _itinerary(rng, 60, 300),
        _itinerary(rng, 4, 299),
    ]


def _points(rng, n, lo, hi):
    pts = set()
    while len(pts) < n:
        pts.add((rng.randint(lo, hi), rng.randint(lo, hi)))
    return [list(p) for p in pts]


def _mst_cases(rng):
    return [
        [[[0, 0]]],
        [[[-1000000, -1000000], [1000000, 1000000]]],
        [_points(rng, 10, -100, 100)],
        [_points(rng, 1000, -1000000, 1000000)],
        [_points(rng, 1000, -50, 50)],
        [[[i, 0] for i in range(-500, 500)]],
        [_points(rng, 1000, 0, 1000000)],
        [[[i * 1000, (i * i) % 1999] for i in range(1000)]],
    ]


def _delay_cases(rng):
    chain = [[i, i + 1, 1] for i in range(1, 100)] + [[1, j, 100] for j in range(3, 101)]
    rng.shuffle(chain)
    return [
        [[[1, 2, 5]], 2, 2],
        [[[1, 2, 0]], 2, 1],
        [_weighted_directed(rng, 100, 6000, 0, 100, 1), 100, 1],
        [_weighted_directed(rng, 100, 6000, 0, 0, 1), 100, 37],
        [_weighted_directed(rng, 100, 300, 1, 100, 1), 100, 50],
        [_weighted_directed(rng, 100, 99, 1, 100, 1), 100, 1],
        [chain, 100, 1],
        [[[2, 1, 3], [3, 1, 4]], 3, 1],
        [_weighted_directed(rng, 30, 870, 1, 100, 1), 30, 30],
    ]


def _swim_cases(rng):
    def perm_grid(n):
        vals = list(range(n * n))
        rng.shuffle(vals)
        return [vals[i * n:(i + 1) * n] for i in range(n)]

    lowcorners = perm_grid(50)
    flat = [v for row in lowcorners for v in row]
    for target, (r, c) in ((0, (0, 0)), (1, (49, 49))):
        i = flat.index(target)
        flat[i], flat[r * 50 + c] = flat[r * 50 + c], flat[i]
    lowcorners = [flat[i * 50:(i + 1) * 50] for i in range(50)]
    snake_cells = [(i, j if i % 2 == 0 else 49 - j) for i in range(50) for j in range(50)]
    snake = [[0] * 50 for _ in range(50)]
    for v, (i, j) in enumerate(snake_cells):
        snake[i][j] = v
    return [
        [[[0]]],
        [[[0, 1], [2, 3]]],
        [[[3, 2], [1, 0]]],
        [perm_grid(50)],
        [perm_grid(50)],
        [lowcorners],
        [snake],
        [[[i * 50 + j for j in range(50)] for i in range(50)]],
        [perm_grid(7)],
    ]


def _alien_words(rng, k, count, maxlen):
    letters = rng.sample("abcdefghijklmnopqrstuvwxyz", k)
    rank = {c: i for i, c in enumerate(letters)}
    words = [word(rng, rng.randint(1, maxlen), letters) for _ in range(count)]
    words.sort(key=lambda w: [rank[c] for c in w])
    return words


def _alien_cases(rng):
    swapped = _alien_words(rng, 6, 100, 8)
    for i in range(len(swapped) - 1):
        a, b = swapped[i], swapped[i + 1]
        if a != b and not b.startswith(a):
            swapped[i], swapped[i + 1] = b, a
            break
    prefix = _alien_words(rng, 10, 99, 20)
    k = rng.randrange(len(prefix))
    prefix.insert(k, prefix[k] + "q")  # longer word before its own prefix
    prefix[k], prefix[k + 1] = prefix[k + 1], prefix[k]
    return [
        [["z"]],
        [["abc", "ab"]],
        [["ab", "ba", "ab"]],
        [["aa", "aa"]],
        [_alien_words(rng, 26, 100, 100)],
        [_alien_words(rng, 5, 100, 10)],
        [_alien_words(rng, 26, 30, 3)],
        [swapped],
        [prefix],
        [_alien_words(rng, 3, 100, 100)],
    ]


def _flight_cases(rng):
    def dense(n):
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
        chosen = rng.sample(pairs, n * (n - 1) // 2)
        return [[a, b, rng.randint(1, 10000)] for a, b in chosen]

    # Long cheap chain 0->1->...->99, expensive direct shortcuts from 0.
    ladder = [[i, i + 1, 1] for i in range(99)] + [[0, j, 100 * j] for j in range(2, 100)]
    rng.shuffle(ladder)
    return [
        [3, [[0, 1, 5]], 0, 2, 1],
        [4, [[0, 1, 1], [1, 2, 1], [0, 2, 5], [2, 3, 1]], 0, 3, 1],
        [100, dense(100), 0, 99, 99],
        [100, dense(100), 5, 42, 2],
        [100, dense(100), 17, 3, 0],
        [100, ladder, 0, 99, 98],
        [100, ladder, 0, 99, 50],
        [100, ladder, 0, 99, 97],
        [2, [], 0, 1, 1],
        [30, [[a, b, rng.randint(1, 10000)] for a, b in rng.sample([(a, b) for a in range(30) for b in range(30) if a != b], 200)], 3, 7, 4],
    ]


PROBLEMS = [
    problem(
        slug="number-of-islands",
        title="Number of Islands",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "dfs", "matrix", "union-find"],
        statement="""
You are given a rectangular map `grid` where every cell is either `"1"` (land) or `"0"` (water).

Land cells that touch horizontally or vertically belong to the same island; diagonal contact does not connect them. Everything outside the map is water.

Return how many separate islands the map contains.
""",
        constraints="- `1 <= m, n <= 300` (`m` rows, `n` columns)\n- `grid[i][j]` is `\"0\"` or `\"1\"`.",
        hints=["Each time you meet land you have not visited yet, you have found a new island.", "Flood the whole island (BFS or DFS) so its other cells are not counted again."],
        editorial="Scan every cell. When an unvisited land cell is found, increase the counter and flood-fill from it, marking every reachable land cell as visited (an explicit stack avoids deep recursion). Each cell is processed a constant number of times: O(m·n) time and O(m·n) space in the worst case.",
        signature=fn("numIslands", [("grid", "char[][]")], "int"),
        samples=[
            ([[["1", "1", "0", "0"], ["0", "1", "0", "1"], ["1", "0", "0", "1"]]], "Three islands: the top-left pair, the right column pair, and the lone cell at the bottom left."),
            ([[["1", "0", "1"], ["0", "1", "0"]]], "Diagonal neighbours do not connect, so every land cell is its own island."),
        ],
        hidden=_islands_cases,
        reference='''
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        m, n = len(grid), len(grid[0])
        seen = [[False] * n for _ in range(m)]
        count = 0
        for i in range(m):
            for j in range(n):
                if grid[i][j] != "1" or seen[i][j]:
                    continue
                count += 1
                seen[i][j] = True
                stack = [(i, j)]
                while stack:
                    r, c = stack.pop()
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < m and 0 <= nc < n and not seen[nr][nc] and grid[nr][nc] == "1":
                            seen[nr][nc] = True
                            stack.append((nr, nc))
        return count
''',
    ),
    problem(
        slug="max-area-of-island",
        title="Max Area of Island",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "dfs", "bfs", "matrix"],
        statement="""
A binary matrix `grid` marks land with `1` and water with `0`. An island is a group of land cells connected through their four edges (up, down, left, right). Its area is the number of cells in it.

Return the area of the largest island, or `0` if there is no land at all.
""",
        constraints="- `1 <= m, n <= 50`\n- `grid[i][j]` is `0` or `1`.",
        hints=["Flood-fill each island once and count the cells you visit."],
        editorial="Iterate over the cells; from every unvisited land cell, run an iterative DFS that marks and counts the island's cells. Keep the maximum count. O(m·n) time and space.",
        signature=fn("maxAreaOfIsland", [("grid", "int[][]")], "int"),
        samples=[
            ([[[1, 1, 0, 0, 1], [0, 1, 0, 1, 1], [0, 0, 0, 0, 1]]], "The right-hand island has 4 cells; the left one has 3."),
            ([[[0, 0], [0, 0]]], "No land, so the answer is 0."),
        ],
        hidden=_area_cases,
        reference='''
class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        seen = [[False] * n for _ in range(m)]
        best = 0
        for i in range(m):
            for j in range(n):
                if grid[i][j] != 1 or seen[i][j]:
                    continue
                seen[i][j] = True
                stack, area = [(i, j)], 0
                while stack:
                    r, c = stack.pop()
                    area += 1
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < m and 0 <= nc < n and not seen[nr][nc] and grid[nr][nc] == 1:
                            seen[nr][nc] = True
                            stack.append((nr, nc))
                best = max(best, area)
        return best
''',
    ),
    problem(
        slug="pacific-atlantic-water-flow",
        title="Pacific Atlantic Water Flow",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "dfs", "matrix"],
        statement="""
An island is described by an `m x n` matrix `heights`, where `heights[r][c]` is the elevation of cell `(r, c)`. One ocean (the "Pacific") touches the island's top and left edges; another (the "Atlantic") touches its bottom and right edges.

Rain on a cell can move to any of its four neighbours whose elevation is **less than or equal to** the current cell's. Water on a border cell can drain into the ocean adjacent to that border.

Return the coordinates `[r, c]` of every cell from which rain can reach **both** oceans. The cells may be listed in any order.
""",
        constraints="- `1 <= m, n <= 200`\n- `0 <= heights[r][c] <= 10^5`",
        hints=["Instead of asking where water from each cell can go, ask which cells each ocean can be reached from.", "Walk uphill from the ocean borders: a cell is reachable if it is at least as high as the cell you came from."],
        editorial="Run one BFS from all Pacific border cells and one from all Atlantic border cells, moving only to neighbours with height `>=` the current cell. A cell visited by both searches drains into both oceans. Each search is O(m·n), compared to O((m·n)^2) for simulating water from every cell.",
        signature=fn("pacificAtlantic", [("heights", "int[][]")], "list<list<int>>"),
        checker="ANY_ORDER",
        samples=[
            ([[[3, 3, 4], [2, 1, 5], [6, 2, 2]]], "For example, the 5 at [1,2] flows left/up to the Pacific edge via the 4 and right to the Atlantic directly."),
            ([[[1, 1], [1, 1]]], "A flat island: every cell reaches both oceans."),
        ],
        hidden=_pacific_cases,
        reference='''
class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        m, n = len(heights), len(heights[0])

        def climb(starts):
            seen = [[False] * n for _ in range(m)]
            q = deque()
            for r, c in starts:
                if not seen[r][c]:
                    seen[r][c] = True
                    q.append((r, c))
            while q:
                r, c = q.popleft()
                h = heights[r][c]
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < m and 0 <= nc < n and not seen[nr][nc] and heights[nr][nc] >= h:
                        seen[nr][nc] = True
                        q.append((nr, nc))
            return seen

        pac = climb([(0, c) for c in range(n)] + [(r, 0) for r in range(m)])
        atl = climb([(m - 1, c) for c in range(n)] + [(r, n - 1) for r in range(m)])
        return [[r, c] for r in range(m) for c in range(n) if pac[r][c] and atl[r][c]]
''',
    ),
    problem(
        slug="surrounded-regions",
        title="Surrounded Regions",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "dfs", "matrix", "union-find"],
        statement="""
A board `board` contains only the characters `"X"` and `"O"`. Group the `"O"` cells into regions, where two `"O"` cells are in the same region if they share an edge.

A region is **captured** if none of its cells lies on the outer border of the board. Replace every `"O"` in every captured region with `"X"`; regions that touch the border stay as they are.

Modify `board` **in place**; the function returns nothing and the judge prints the board afterwards.
""",
        constraints="- `1 <= m, n <= 200`\n- `board[i][j]` is `\"X\"` or `\"O\"`.",
        hints=["It is easier to find the regions that survive than the ones that are captured.", "Every surviving `O` is connected to an `O` on the border."],
        editorial="Flood-fill from every border `O`, temporarily marking reached cells (for example with `#`). Then scan the board: remaining `O` cells were not reachable and become `X`, and marked cells turn back into `O`. O(m·n) time; use an explicit stack or queue to avoid deep recursion.",
        signature=fn("solve", [("board", "char[][]")], "void", output_param=0),
        samples=[
            ([[["X", "X", "X", "X"], ["X", "O", "X", "O"], ["X", "O", "O", "X"], ["X", "X", "O", "X"]]], "The region containing [1,1] reaches the bottom edge through [3,2], so it survives; nothing is captured except... nothing — every O here touches the border through its region."),
            ([[["X", "X", "X"], ["X", "O", "X"], ["X", "X", "X"]]], "The single O in the centre is enclosed and becomes X."),
        ],
        hidden=_surrounded_cases,
        reference='''
class Solution:
    def solve(self, board: List[List[str]]) -> None:
        m, n = len(board), len(board[0])
        stack = [(r, c) for r in range(m) for c in (0, n - 1)] + [(r, c) for r in (0, m - 1) for c in range(n)]
        while stack:
            r, c = stack.pop()
            if 0 <= r < m and 0 <= c < n and board[r][c] == "O":
                board[r][c] = "#"
                stack.extend(((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))
        for r in range(m):
            row = board[r]
            for c in range(n):
                row[c] = "O" if row[c] == "#" else "X"
''',
    ),
    problem(
        slug="rotting-oranges",
        title="Rotting Oranges",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "matrix"],
        statement="""
A crate is modelled as an `m x n` grid. Each cell is `0` (empty), `1` (a fresh orange) or `2` (a rotten orange).

Every minute, each fresh orange that shares an edge with a rotten orange becomes rotten itself.

Return the number of minutes that pass until no fresh orange remains. If some fresh orange can never rot, return `-1`. If there are no fresh oranges at the start, the answer is `0`.
""",
        constraints="- `1 <= m, n <= 10`\n- `grid[i][j]` is `0`, `1` or `2`.",
        hints=["All rotten oranges spread at the same time — start a single BFS from all of them together.", "Process the queue one level (one minute) at a time."],
        editorial="Put every rotten orange in a queue and count the fresh ones. Run a level-by-level BFS: each level is one minute, and every fresh neighbour that is reached becomes rotten and is enqueued. When the queue empties, return the number of minutes if no fresh orange is left, else `-1`. O(m·n).",
        signature=fn("orangesRotting", [("grid", "int[][]")], "int"),
        samples=[
            ([[[2, 1, 0], [1, 1, 1], [0, 0, 1]]], "The rot reaches the bottom-right orange after 4 minutes."),
            ([[[1, 0, 2]]], "The fresh orange is cut off by the empty cell, so the answer is -1."),
        ],
        hidden=_rotting_cases,
        reference='''
class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        q = deque((r, c) for r in range(m) for c in range(n) if grid[r][c] == 2)
        fresh = sum(row.count(1) for row in grid)
        minutes = 0
        while q and fresh:
            minutes += 1
            for _ in range(len(q)):
                r, c = q.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                        grid[nr][nc] = 2
                        fresh -= 1
                        q.append((nr, nc))
        return -1 if fresh else minutes
''',
    ),
    problem(
        slug="walls-and-gates",
        title="Walls and Gates",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "matrix"],
        statement="""
A floor plan `rooms` is an `m x n` grid with three kinds of cells:

- `-1` is a wall,
- `0` is a gate,
- `2147483647` (2^31 - 1) is an empty room.

Fill **in place** every empty room with the number of steps to its nearest gate, moving one cell at a time up, down, left or right and never through walls. Rooms that cannot reach any gate keep the value `2147483647`.

The function returns nothing; the judge prints `rooms` after it returns.
""",
        constraints="- `1 <= m, n <= 250`\n- `rooms[i][j]` is `-1`, `0` or `2147483647`.",
        hints=["Searching from every room separately repeats a lot of work.", "Start one BFS from all gates at once: the first time a room is reached is its shortest distance."],
        editorial="Enqueue every gate, then run a multi-source BFS. When an empty room (still `2^31 - 1`) is reached from a cell with distance `d`, set it to `d + 1` and enqueue it. Each cell enters the queue at most once: O(m·n), whereas a BFS per gate costs O(gates·m·n).",
        signature=fn("wallsAndGates", [("rooms", "int[][]")], "void", output_param=0),
        samples=[
            ([[[2147483647, -1, 0], [2147483647, 2147483647, 2147483647], [0, -1, 2147483647]]], "Each room gets the distance to whichever gate is closer."),
            ([[[2147483647, -1], [-1, 0]]], "The top-left room is walled off and keeps 2147483647."),
        ],
        hidden=_gates_cases,
        reference='''
class Solution:
    def wallsAndGates(self, rooms: List[List[int]]) -> None:
        EMPTY = 2147483647
        m, n = len(rooms), len(rooms[0])
        q = deque((r, c) for r in range(m) for c in range(n) if rooms[r][c] == 0)
        while q:
            r, c = q.popleft()
            d = rooms[r][c] + 1
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and rooms[nr][nc] == EMPTY:
                    rooms[nr][nc] = d
                    q.append((nr, nc))
''',
    ),
    problem(
        slug="course-schedule",
        title="Course Schedule",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "topological-sort", "dfs", "bfs"],
        statement="""
There are `numCourses` courses labelled `0` to `numCourses - 1`. Each pair `prerequisites[i] = [a, b]` means course `b` must be completed before course `a` can be taken.

Return `true` if it is possible to complete every course, and `false` otherwise.
""",
        constraints="- `1 <= numCourses <= 2000`\n- `0 <= prerequisites.length <= 5000`\n- `prerequisites[i].length == 2`, `0 <= a, b < numCourses`, `a != b`\n- All pairs are distinct.",
        hints=["Model courses as nodes and prerequisites as directed edges.", "All courses can be finished exactly when the graph has no directed cycle."],
        editorial="Kahn's algorithm: compute in-degrees, start a queue with every course that has none, and repeatedly take a course and decrement its dependants' in-degrees. If every course is taken, there is no cycle. O(V + E). A DFS with three colours (unvisited / in progress / done) works as well.",
        signature=fn("canFinish", [("numCourses", "int"), ("prerequisites", "int[][]")], "boolean"),
        samples=[
            ([3, [[1, 0], [2, 1]]], "Take 0, then 1, then 2."),
            ([3, [[0, 1], [1, 2], [2, 0]]], "The three courses depend on each other in a loop."),
        ],
        hidden=_course_cases,
        reference='''
class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        adj = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            adj[b].append(a)
            indeg[a] += 1
        q = deque(i for i in range(numCourses) if indeg[i] == 0)
        done = 0
        while q:
            u = q.popleft()
            done += 1
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return done == numCourses
''',
    ),
    problem(
        slug="course-schedule-ii",
        title="Course Schedule II",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "topological-sort", "bfs", "dfs"],
        statement="""
There are `numCourses` courses labelled `0` to `numCourses - 1`, and `prerequisites[i] = [a, b]` means course `b` has to be finished before course `a`.

Return an order in which all courses can be taken. If several orders work, any of them is accepted. If no order exists, return an empty array.
""",
        constraints="- `1 <= numCourses <= 2000`\n- `0 <= prerequisites.length <= 5000`\n- `prerequisites[i].length == 2`, `0 <= a, b < numCourses`, `a != b`\n- All pairs are distinct.",
        hints=["This is a topological sort of the prerequisite graph.", "If the sort cannot place every course, there is a cycle."],
        editorial="Run Kahn's algorithm, appending each course to the answer when it is removed from the queue. If the answer ends up shorter than `numCourses`, some courses lie on a cycle: return `[]`. O(V + E).",
        signature=fn("findOrder", [("numCourses", "int"), ("prerequisites", "int[][]")], "int[]"),
        checker="SPECIAL",
        special_judge="course-schedule-ii",
        samples=[
            ([4, [[1, 0], [2, 0], [3, 1], [3, 2]]], "0 first, 3 last; 1 and 2 may come in either order."),
            ([2, [[0, 1], [1, 0]]], "Impossible, so the answer is []."),
        ],
        hidden=_course_cases,
        reference='''
class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            adj[b].append(a)
            indeg[a] += 1
        q = deque(i for i in range(numCourses) if indeg[i] == 0)
        order = []
        while q:
            u = q.popleft()
            order.append(u)
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return order if len(order) == numCourses else []
''',
    ),
    problem(
        slug="redundant-connection",
        title="Redundant Connection",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "union-find", "dfs"],
        statement="""
A tree with `n` nodes labelled `1` to `n` had **one extra edge** added between two distinct nodes that were not already directly connected. The resulting graph is given as the list `edges`, where `edges[i] = [a, b]` is an undirected edge.

Return an edge whose removal turns the graph back into a tree. If more than one edge qualifies, return the one that appears **last** in `edges`.
""",
        constraints="- `n == edges.length`, `3 <= n <= 1000`\n- `1 <= a < b <= n`\n- No repeated edges; the graph is connected.",
        hints=["Add edges one by one. The first edge whose endpoints are already connected closes the cycle.", "Union-find tells you in near O(1) whether two nodes are already connected."],
        editorial="Process the edges in order with a disjoint-set union. Before merging `a` and `b`, check whether they already share a root; the first edge for which they do is the last cycle edge in input order (every later edge is a tree edge relative to the earlier ones), so return it. O(n α(n)).",
        signature=fn("findRedundantConnection", [("edges", "int[][]")], "int[]"),
        samples=[
            ([[[1, 2], [2, 3], [1, 3]]], "The three edges form a triangle; the last of them is returned."),
            ([[[1, 4], [2, 4], [3, 4], [2, 3], [4, 5]]], "Removing [2,3] breaks the only cycle 2-4-3."),
        ],
        hidden=lambda rng: [
            [[[1, 2], [1, 3], [2, 3]]],
            [_redundant(rng, 10)],
            [_redundant(rng, 100)],
            [_redundant(rng, 1000)],
            [_redundant(rng, 1000)],
            [_redundant(rng, 1000, path=True)],
            [[[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]],
        ],
        reference='''
class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        parent = list(range(len(edges) + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return [a, b]
            parent[ra] = rb
        return []
''',
    ),
    problem(
        slug="number-of-connected-components-in-an-undirected-graph",
        title="Number of Connected Components in an Undirected Graph",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "union-find", "dfs", "bfs"],
        statement="""
A graph has `n` nodes labelled `0` to `n - 1`, and `edges[i] = [a, b]` is an undirected edge between `a` and `b`.

Return the number of connected components — maximal groups of nodes in which every node can reach every other node along the edges. A node with no edges is a component on its own.
""",
        constraints="- `1 <= n <= 2000`\n- `0 <= edges.length <= 5000`\n- `0 <= a, b < n`, `a != b`\n- No edge is listed twice.",
        hints=["Start with n components; every edge that joins two different components reduces the count by one."],
        editorial="Union-find with path compression: start with `n` components and decrement whenever an edge merges two different roots. Alternatively, count how many BFS/DFS traversals are needed to visit every node. O(n + E·α(n)).",
        signature=fn("countComponents", [("n", "int"), ("edges", "int[][]")], "int"),
        samples=[
            ([6, [[0, 1], [1, 2], [4, 5]]], "Components {0,1,2}, {3} and {4,5}."),
            ([4, [[0, 1], [1, 2], [2, 3], [3, 0]]], "A single cycle through all four nodes."),
        ],
        hidden=lambda rng: [
            [1, []],
            [7, []],
            [2, [[1, 0]]],
            [2000, _random_edges(rng, 2000, 5000)],
            [2000, _random_edges(rng, 2000, 1000)],
            [2000, _random_edges(rng, 2000, 1800)],
            [2000, _tree_edges(rng, 2000, path=True)],
            [2000, [[2 * i, 2 * i + 1] for i in range(1000)]],
            [50, _random_edges(rng, 50, 40)],
        ],
        reference='''
class Solution:
    def countComponents(self, n: int, edges: List[List[int]]) -> int:
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        count = n
        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                count -= 1
        return count
''',
    ),
    problem(
        slug="graph-valid-tree",
        title="Graph Valid Tree",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "union-find", "dfs", "bfs"],
        statement="""
You are given `n` nodes labelled `0` to `n - 1` and a list of undirected edges `edges`, where `edges[i] = [a, b]`.

Return `true` if these edges form a valid tree — the graph is connected and has no cycles — and `false` otherwise.
""",
        constraints="- `1 <= n <= 2000`\n- `0 <= edges.length <= 5000`\n- `0 <= a, b < n`, `a != b`\n- No edge is listed twice.",
        hints=["A tree on n nodes has exactly n - 1 edges.", "With exactly n - 1 edges, the graph is a tree if and only if it is connected (equivalently, acyclic)."],
        editorial="If `edges.length != n - 1`, return `false`. Otherwise union the endpoints of every edge; if some edge joins two nodes that already share a root there is a cycle (and therefore the graph is disconnected), so return `false`. O(n α(n)).",
        signature=fn("validTree", [("n", "int"), ("edges", "int[][]")], "boolean"),
        samples=[
            ([5, [[0, 1], [0, 2], [2, 3], [2, 4]]], "Connected, no cycles, four edges for five nodes."),
            ([4, [[0, 1], [1, 2], [2, 0]]], "There is a cycle and node 3 is unreachable."),
        ],
        hidden=lambda rng: [
            [1, []],
            [2, []],
            [2, [[0, 1]]],
            [2000, _tree_edges(rng, 2000)],
            [2000, _tree_edges(rng, 2000) + [[0, 1999]] if True else []],
            [2000, _tree_edges(rng, 2000, star=True)],
            [2000, _tree_edges(rng, 1999, path=True)[:-1] + [[0, 1999]] + _random_edges(rng, 3, 3)[:1]],
            [2000, _random_edges(rng, 2000, 5000)],
            [10, [[0, 1], [1, 2], [2, 0], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8], [8, 9]]],
        ],
        reference='''
class Solution:
    def validTree(self, n: int, edges: List[List[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            parent[ra] = rb
        return True
''',
    ),
    problem(
        slug="word-ladder",
        title="Word Ladder",
        difficulty="HARD",
        topics=["graphs"],
        tags=["graph", "bfs", "string", "hash-map"],
        statement="""
A **ladder** from `beginWord` to `endWord` is a sequence of words that starts with `beginWord`, ends with `endWord`, and in which each consecutive pair differs in exactly one letter position. Every word after `beginWord` must appear in `wordList` (`beginWord` itself need not).

Return the number of words in the shortest such ladder, or `0` if no ladder exists.
""",
        constraints="- `1 <= beginWord.length <= 10`\n- `endWord.length == beginWord.length`, and every word in `wordList` has that length too\n- `1 <= wordList.length <= 5000`\n- All words consist of lowercase English letters.\n- `beginWord != endWord`; the words in `wordList` are distinct.",
        hints=["Treat words as nodes and one-letter changes as edges; the answer is a shortest path, so use BFS.", "Comparing every pair of words is too slow. Generate neighbours by changing one position at a time, or bucket words by patterns like `h*t`."],
        editorial="BFS from `beginWord`. To find neighbours quickly, either try all 26 letters at each position and look the result up in a set of unused words, or group words by wildcard patterns (`c*ld`, `co*d`, …). Remove words from the set as they are visited. O(N·L·26) or O(N·L²) including string building, versus O(N²·L) for pairwise comparison.",
        signature=fn("ladderLength", [("beginWord", "string"), ("endWord", "string"), ("wordList", "list<string>")], "int"),
        samples=[
            (["cold", "warm", ["cord", "card", "ward", "warm", "worm"]], "cold -> cord -> card -> ward -> warm has 5 words."),
            (["cold", "warm", ["cord", "card", "ward"]], "warm is not in the list, so no ladder exists."),
        ],
        hidden=_ladder_cases,
        reference='''
class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        unused = set(wordList)
        if endWord not in unused:
            return 0
        unused.discard(beginWord)
        letters = "abcdefghijklmnopqrstuvwxyz"
        frontier, steps = [beginWord], 1
        while frontier:
            steps += 1
            nxt = []
            for w in frontier:
                for i in range(len(w)):
                    head, tail = w[:i], w[i + 1:]
                    for ch in letters:
                        cand = head + ch + tail
                        if cand in unused:
                            if cand == endWord:
                                return steps
                            unused.remove(cand)
                            nxt.append(cand)
            frontier = nxt
        return 0
''',
    ),
    problem(
        slug="reconstruct-itinerary",
        title="Reconstruct Itinerary",
        difficulty="HARD",
        topics=["advanced-graphs"],
        tags=["graph", "eulerian-path", "dfs"],
        statement="""
You are given a list of flight tickets, where `tickets[i] = [from, to]` is a single flight between two airports identified by three capital letters. All the tickets belong to one traveller whose trip starts at `"JFK"`.

Reconstruct the full itinerary: a list of airports that starts at `"JFK"` and uses **every ticket exactly once**. If several itineraries are possible, return the one that is smallest in lexicographical order when compared airport by airport.

Every input admits at least one valid itinerary.
""",
        constraints="- `1 <= tickets.length <= 300`\n- `from` and `to` are three uppercase English letters, `from != to`\n- The same ticket may appear more than once.",
        hints=["Using every edge exactly once is an Eulerian path.", "Greedily taking the smallest destination can get stuck in a dead end; Hierholzer's algorithm fixes this by adding airports to the route when you back out of them."],
        editorial="Sort each airport's destinations. Run Hierholzer's algorithm from `JFK` with an explicit stack: while the top airport still has unused tickets, follow the smallest one; when it has none, pop it onto the route. The route, reversed, is the smallest itinerary. O(E log E) for sorting.",
        signature=fn("findItinerary", [("tickets", "list<list<string>>")], "list<string>"),
        samples=[
            ([[["JFK", "ORD"], ["ORD", "SEA"], ["SEA", "JFK"], ["JFK", "ATL"]]], "JFK -> ATL first would leave the other tickets unused, so the trip goes round via ORD and SEA before ATL."),
            ([[["JFK", "BOS"], ["BOS", "JFK"], ["JFK", "AUS"], ["AUS", "JFK"]]], "Both loops are possible first; AUS comes before BOS."),
        ],
        hidden=_itinerary_cases,
        reference='''
class Solution:
    def findItinerary(self, tickets: List[List[str]]) -> List[str]:
        graph = defaultdict(list)
        for a, b in sorted(tickets, reverse=True):
            graph[a].append(b)
        route, stack = [], ["JFK"]
        while stack:
            while graph[stack[-1]]:
                stack.append(graph[stack[-1]].pop())
            route.append(stack.pop())
        return route[::-1]
''',
    ),
    problem(
        slug="min-cost-to-connect-all-points",
        title="Min Cost to Connect All Points",
        difficulty="MEDIUM",
        topics=["advanced-graphs"],
        tags=["graph", "minimum-spanning-tree", "prim", "union-find"],
        statement="""
You are given `points`, where `points[i] = [x, y]` is a point on a 2D integer grid. Joining two points `[x1, y1]` and `[x2, y2]` costs their Manhattan distance `|x1 - x2| + |y1 - y2|`.

Return the minimum total cost needed so that every point is connected to every other point through some path of joins.
""",
        constraints="- `1 <= points.length <= 1000`\n- `-10^6 <= x, y <= 10^6`\n- All points are distinct.",
        hints=["This is a minimum spanning tree over the complete graph of points.", "With a dense graph, Prim's algorithm with an array of best distances runs in O(n²) without building all edges."],
        editorial="Prim's algorithm: keep, for every point not yet in the tree, the cheapest join to the tree. Repeatedly add the point with the smallest such cost and relax the others using distances to the new point. O(n²) time and O(n) memory. Kruskal over all n(n-1)/2 edges also works in O(n² log n).",
        signature=fn("minCostConnectPoints", [("points", "int[][]")], "int"),
        samples=[
            ([[[0, 0], [3, 1], [1, 4], [5, 5]]], "One optimal set of joins costs 4 + 5 + 6 = 15."),
            ([[[2, -3]]], "A single point needs no joins."),
        ],
        hidden=_mst_cases,
        reference='''
class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        x0, y0 = points[0]
        xs = [p[0] for p in points[1:]]
        ys = [p[1] for p in points[1:]]
        dist = [abs(x - x0) + abs(y - y0) for x, y in zip(xs, ys)]
        total = 0
        while dist:
            best = min(dist)
            i = dist.index(best)
            total += best
            ux, uy = xs[i], ys[i]
            xs[i], ys[i], dist[i] = xs[-1], ys[-1], dist[-1]
            xs.pop(); ys.pop(); dist.pop()
            dist = [d if d < (e := abs(x - ux) + abs(y - uy)) else e for d, x, y in zip(dist, xs, ys)]
        return total
''',
    ),
    problem(
        slug="network-delay-time",
        title="Network Delay Time",
        difficulty="MEDIUM",
        topics=["advanced-graphs"],
        tags=["graph", "dijkstra", "shortest-path", "heap"],
        statement="""
A network has `n` nodes labelled `1` to `n`. Each entry `times[i] = [u, v, w]` is a one-way link: a signal sent from `u` arrives at `v` after `w` time units.

A signal starts at node `k` at time `0`. Return the time at which the last node receives it, or `-1` if some node never receives it.
""",
        constraints="- `1 <= k <= n <= 100`\n- `1 <= times.length <= 6000`\n- `1 <= u, v <= n`, `u != v`, `0 <= w <= 100`\n- Each ordered pair `(u, v)` appears at most once.",
        hints=["Each node receives the signal at its shortest-path distance from k.", "Use Dijkstra's algorithm, then take the largest distance."],
        editorial="Run Dijkstra from `k` with a min-heap, skipping stale entries. If any node stays unreached return `-1`; otherwise return the maximum distance. O(E log V).",
        signature=fn("networkDelayTime", [("times", "int[][]"), ("n", "int"), ("k", "int")], "int"),
        samples=[
            ([[[1, 2, 4], [1, 3, 1], [3, 2, 2], [2, 4, 1]], 4, 1], "Node 2 is reached at time 3 via node 3, and node 4 at time 4."),
            ([[[1, 2, 3]], 3, 1], "Node 3 has no incoming link, so the answer is -1."),
        ],
        hidden=_delay_cases,
        reference='''
class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        adj = [[] for _ in range(n + 1)]
        for u, v, w in times:
            adj[u].append((v, w))
        dist = [None] * (n + 1)
        heap = [(0, k)]
        while heap:
            d, u = heapq.heappop(heap)
            if dist[u] is not None:
                continue
            dist[u] = d
            for v, w in adj[u]:
                if dist[v] is None:
                    heapq.heappush(heap, (d + w, v))
        if any(x is None for x in dist[1:]):
            return -1
        return max(dist[1:])
''',
    ),
    problem(
        slug="swim-in-rising-water",
        title="Swim in Rising Water",
        difficulty="HARD",
        topics=["advanced-graphs"],
        tags=["graph", "dijkstra", "heap", "binary-search", "matrix"],
        statement="""
An `n x n` grid holds the elevation `grid[i][j]` of each square; the values are a permutation of `0, 1, …, n² - 1`.

Water starts rising: at time `t` the water level everywhere is `t`. You can move between two edge-adjacent squares at time `t` only if both of their elevations are at most `t`, and moving itself takes no time.

Starting at the top-left square, return the earliest time at which you can reach the bottom-right square.
""",
        constraints="- `1 <= n <= 50`\n- The values of `grid` are a permutation of `0 .. n² - 1`.",
        hints=["The answer for a path is the highest elevation on it; you want the path that minimises this maximum.", "Dijkstra with `max` instead of `+` solves it; so does binary search on t with a flood fill."],
        editorial="Run Dijkstra-style search from `(0, 0)` with a min-heap keyed by the highest elevation seen on the path so far. The first time `(n-1, n-1)` is popped, its key is the answer. O(n² log n).",
        signature=fn("swimInWater", [("grid", "int[][]")], "int"),
        samples=[
            ([[[0, 2], [1, 3]]], "The destination itself has elevation 3, so the answer is 3."),
            ([[[0, 5, 4], [1, 8, 3], [2, 6, 7]]], "Going down the left column and then right needs t = 7 (blocked by 6 and 7); via the top-right corner needs 5 then 3 then 7 — either way 7."),
        ],
        hidden=_swim_cases,
        reference='''
class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)
        seen = [[False] * n for _ in range(n)]
        heap = [(grid[0][0], 0, 0)]
        seen[0][0] = True
        while heap:
            t, r, c = heapq.heappop(heap)
            if r == n - 1 and c == n - 1:
                return t
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < n and 0 <= nc < n and not seen[nr][nc]:
                    seen[nr][nc] = True
                    heapq.heappush(heap, (max(t, grid[nr][nc]), nr, nc))
        return -1
''',
    ),
    problem(
        slug="alien-dictionary",
        title="Alien Dictionary",
        difficulty="HARD",
        topics=["advanced-graphs"],
        tags=["graph", "topological-sort", "string"],
        statement="""
An alien language uses a subset of the lowercase English letters, but in an unknown order. You are given `words`, a list of words that is claimed to be sorted lexicographically according to the alien order.

Return a string containing every distinct letter that appears in `words` exactly once, arranged in an order consistent with the sorted list. If several orders are consistent, any of them is accepted.

If no order can make `words` sorted, return `""`. Remember that a word comes **before** every longer word it is a prefix of, so a list where a word appears before its own proper prefix is invalid.
""",
        constraints="- `1 <= words.length <= 100`\n- `1 <= words[i].length <= 100`\n- `words[i]` consists of lowercase English letters.",
        hints=["Only adjacent words give information: the first position where they differ says one letter comes before another.", "Collect these letter-before-letter rules as edges and topologically sort them."],
        editorial="Create a node for every letter that occurs. For each adjacent pair of words, find the first differing position and add an edge from the earlier word's letter to the later word's letter; if there is no differing position but the first word is longer, return `\"\"`. Topologically sort the letters (Kahn's algorithm); if a cycle prevents placing every letter, return `\"\"`. O(total length of words).",
        signature=fn("alienOrder", [("words", "string[]")], "string"),
        checker="SPECIAL",
        special_judge="alien-dictionary",
        samples=[
            ([["bca", "bcd", "ad", "dd"]], "The pairs give a < d and b < a, and c has no constraint, so b, a, d must appear in that relative order (e.g. \"bcad\")."),
            ([["ab", "ba", "aa"]], "The pairs say a < b and b < a, which is impossible."),
        ],
        hidden=_alien_cases,
        reference='''
class Solution:
    def alienOrder(self, words: List[str]) -> str:
        adj = {c: set() for w in words for c in w}
        indeg = {c: 0 for c in adj}
        for a, b in zip(words, words[1:]):
            for x, y in zip(a, b):
                if x != y:
                    if y not in adj[x]:
                        adj[x].add(y)
                        indeg[y] += 1
                    break
            else:
                if len(a) > len(b):
                    return ""
        q = deque(sorted(c for c in indeg if indeg[c] == 0))
        out = []
        while q:
            c = q.popleft()
            out.append(c)
            for d in sorted(adj[c]):
                indeg[d] -= 1
                if indeg[d] == 0:
                    q.append(d)
        return "".join(out) if len(out) == len(adj) else ""
''',
    ),
    problem(
        slug="cheapest-flights-within-k-stops",
        title="Cheapest Flights Within K Stops",
        difficulty="MEDIUM",
        topics=["advanced-graphs"],
        tags=["graph", "bellman-ford", "shortest-path", "dynamic-programming"],
        statement="""
There are `n` cities labelled `0` to `n - 1`. Each `flights[i] = [from, to, price]` is a one-way flight costing `price`.

Return the cheapest total price to travel from `src` to `dst` using **at most `k` stops** (intermediate cities, not counting `src` and `dst`). If no such route exists, return `-1`.
""",
        constraints="- `2 <= n <= 100`\n- `0 <= flights.length <= n * (n - 1) / 2`\n- `0 <= from, to < n`, `from != to`, `1 <= price <= 10^4`\n- There is at most one flight for each ordered pair of cities.\n- `0 <= src, dst, k < n`, `src != dst`",
        hints=["At most k stops means at most k + 1 flights.", "Bellman-Ford limited to k + 1 rounds works — but each round must relax from the previous round's prices only."],
        editorial="Keep `best[v]`, the cheapest price to reach `v` with at most `i` flights. Run `k + 1` rounds; in each, copy `best` and relax every flight using the copy from the previous round, so a single round never chains two flights. Stop early if nothing changes. O(k·E). A BFS or Dijkstra over `(city, stops)` states also works; plain Dijkstra on price alone is wrong because a cheaper path may use too many stops.",
        signature=fn("findCheapestPrice", [("n", "int"), ("flights", "int[][]"), ("src", "int"), ("dst", "int"), ("k", "int")], "int"),
        samples=[
            ([4, [[0, 1, 50], [1, 3, 50], [0, 2, 10], [2, 1, 10], [0, 3, 300]], 0, 3, 1], "0 -> 1 -> 3 costs 100 with one stop; the cheaper 0 -> 2 -> 1 -> 3 (70) needs two stops."),
            ([3, [[0, 1, 5], [1, 2, 5]], 0, 2, 0], "With no stops allowed, there is no direct flight, so -1."),
        ],
        hidden=_flight_cases,
        reference='''
class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        INF = float("inf")
        best = [INF] * n
        best[src] = 0
        for _ in range(k + 1):
            nxt = best[:]
            changed = False
            for u, v, p in flights:
                bu = best[u]
                if bu != INF and bu + p < nxt[v]:
                    nxt[v] = bu + p
                    changed = True
            best = nxt
            if not changed:
                break
        return -1 if best[dst] == INF else best[dst]
''',
    ),
]
