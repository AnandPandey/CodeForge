"""
Judged versions of catalog problems that were link-outs only (graphs, DP,
backtracking). Original statements; LeetCode-compatible signatures.
"""
from cf import problem, fn


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def _bip_graph(rng, n, extra, odd=False):
    """Connected bipartite graph on n nodes (adjacency lists); optionally with one same-side edge."""
    side = [0] * n
    edges = set()
    for v in range(1, n):
        side[v] = rng.randint(0, 1)
        opp = [u for u in range(v) if side[u] != side[v]]
        if not opp:
            side[v] = 1 - side[v]
            opp = [u for u in range(v) if side[u] != side[v]]
        u = rng.choice(opp)
        edges.add((min(u, v), max(u, v)))
    a = [i for i in range(n) if side[i] == 0]
    b = [i for i in range(n) if side[i] == 1]
    if a and b:
        for _ in range(extra):
            u, v = rng.choice(a), rng.choice(b)
            edges.add((min(u, v), max(u, v)))
    if odd:
        grp = a if len(a) >= 2 else b
        u, v = rng.sample(grp, 2)
        edges.add((min(u, v), max(u, v)))
    return _adj(n, edges, rng)


def _adj(n, edges, rng):
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    for x in g:
        rng.shuffle(x)
    return g


def _merge(g1, g2):
    off = len(g1)
    return g1 + [[x + off for x in row] for row in g2]


def _complete_bip(rng, a, b):
    n = a + b
    edges = {(i, a + j) for i in range(a) for j in range(b)}
    return _adj(n, edges, rng)


def _cycle(n, rng):
    return _adj(n, {(min(i, (i + 1) % n), max(i, (i + 1) % n)) for i in range(n)}, rng)


def _bip_cases(rng):
    big_ok = _bip_graph(rng, 1000, 8000)
    big_bad = _bip_graph(rng, 1000, 8000, odd=True)
    mixed = _merge(_merge(_bip_graph(rng, 300, 600), [[1, 2], [0, 2], [0, 1]]), _bip_graph(rng, 200, 300))
    return [
        [[[]]],
        [[[], []]],
        [[[1], [0]]],
        [_cycle(3, rng)],
        [_cycle(4, rng)],
        [_cycle(999, rng)],
        [_cycle(1000, rng)],
        [_complete_bip(rng, 40, 60)],
        [big_ok],
        [big_bad],
        [mixed],
        [_bip_graph(rng, 12, 6, odd=True)],
    ]


def _grid01(rng, n, p):
    g = [[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)]
    g[0][0] = 0
    g[-1][-1] = 0
    return g


def _open_snake(n):
    """Corridor winding through rows 0,2,4,...; odd rows are walls with a single gap alternating ends."""
    g = [[0] * n if i % 2 == 0 else [1] * n for i in range(n)]
    for i in range(1, n, 2):
        g[i][n - 1 if (i // 2) % 2 == 0 else 0] = 0
    return g


def _bmatrix_cases(rng):
    diag_block = [[0] * 5 for _ in range(5)]
    for i in range(5):
        diag_block[i][4 - i] = 1  # anti-diagonal wall: diagonal moves cannot cross it? they can't pass a full wall
    return [
        [[[0]]],
        [[[1]]],
        [[[0, 1], [1, 0]]],
        [[[0, 0], [0, 1]]],
        [[[1, 0], [0, 0]]],
        [diag_block],
        [_grid01(rng, 12, 0.35)],
        [_grid01(rng, 60, 0.3)],
        [_grid01(rng, 200, 0.25)],
        [[[0] * 200 for _ in range(200)]],
        [_open_snake(199)],
        [_grid01(rng, 200, 0.45)],
    ]


def _lock_cases(rng):
    def rs():
        return "".join(rng.choice("0123456789") for _ in range(4))

    def rand_dead(k, avoid):
        s = set()
        while len(s) < k:
            x = rs()
            if x not in avoid:
                s.add(x)
        return sorted(s, key=lambda _: rng.random())

    def neighbours(t):
        out = []
        for i in range(4):
            for d in (1, -1):
                out.append(t[:i] + str((int(t[i]) + d) % 10) + t[i + 1:])
        return out

    t1 = "7391"
    t2 = "0201"
    t3 = "5555"
    return [
        [[], "0000"],
        [["0000"], "8888"],
        [[], "9999"],
        [neighbours(t3), t3],
        [rand_dead(500, {"0000", t1}), t1],
        [rand_dead(500, {"0000", "6428"}), "6428"],
        [rand_dead(300, {"0000", t2}) , t2],
        [["0201", "0101", "0102", "1212", "2002"], "0202"],
        [rand_dead(499, {"0000", "1111"}) + ["0001"], "1111"],
        [neighbours("0001")[:7] + ["0010", "0100"], "0001"],
        [["8888"], "0009"],
    ]


def _grid_vals(rng, r, c, hi):
    return [[rng.randint(0, hi) for _ in range(c)] for _ in range(r)]


def _char_matrix(rng, r, c, p):
    return [["1" if rng.random() < p else "0" for _ in range(c)] for _ in range(r)]


def _pal_str(rng, n, alpha):
    return "".join(rng.choice(alpha) for _ in range(n))


def _noisy_pal(rng, n, alpha):
    half = [rng.choice(alpha) for _ in range(n // 2)]
    mid = [rng.choice(alpha)] if n % 2 else []
    s = half + mid + half[::-1]
    for _ in range(n // 10):
        s[rng.randrange(n)] = rng.choice(alpha)
    return "".join(s)


PROBLEMS = [
    problem(
        slug="is-graph-bipartite",
        title="Is Graph Bipartite?",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "dfs", "coloring"],
        statement="""
You are given an undirected graph with `n` nodes numbered `0` to `n - 1`, described by `graph`: `graph[u]` lists every node adjacent to `u`.

The graph is *two-colourable* if its nodes can be split into two groups so that every edge joins a node of one group to a node of the other group (no edge has both ends in the same group). The graph may be disconnected.

Return `true` if such a split exists, otherwise `false`.
""",
        constraints="- `1 <= n <= 1000`\n- `0 <= graph[u].length < n`\n- No self loops, no repeated neighbours.\n- If `v` is in `graph[u]` then `u` is in `graph[v]`.",
        hints=["Colour a node, then force all of its neighbours to the opposite colour.", "Every connected component must be tried separately.", "A conflict means an odd cycle exists."],
        editorial="Run BFS/DFS from every uncoloured node, alternating colours along edges. If an edge ever joins two nodes with the same colour the answer is false. O(V + E).",
        signature=fn("isBipartite", [("graph", "int[][]")], "boolean"),
        samples=[
            ([[[1, 3], [0, 2], [1, 3], [0, 2]]], "A square can be coloured alternately."),
            ([[[1, 2], [0, 2], [0, 1]]], "A triangle forces two neighbours to share a colour."),
        ],
        hidden=_bip_cases,
        reference='''
class Solution:
    def isBipartite(self, graph: List[List[int]]) -> bool:
        n = len(graph)
        color = [-1] * n
        for s in range(n):
            if color[s] != -1:
                continue
            color[s] = 0
            stack = [s]
            while stack:
                u = stack.pop()
                for v in graph[u]:
                    if color[v] == -1:
                        color[v] = 1 - color[u]
                        stack.append(v)
                    elif color[v] == color[u]:
                        return False
        return True
''',
    ),
    problem(
        slug="shortest-path-in-binary-matrix",
        title="Shortest Path in Binary Matrix",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "grid"],
        statement="""
`grid` is an `n × n` matrix of `0` (open) and `1` (blocked) cells. A route starts at the top-left cell and ends at the bottom-right cell, stepping only on open cells. From a cell you may move to any of its up to 8 neighbours (horizontally, vertically or diagonally).

Return the number of cells on the shortest such route (counting both the first and the last cell), or `-1` if no route exists.
""",
        constraints="- `1 <= n <= 200`\n- `grid[i][j]` is `0` or `1`",
        hints=["All moves cost the same, so think breadth-first search.", "Check the start and end cells before searching."],
        editorial="BFS from the top-left over 8 directions, marking cells visited when enqueued. The distance level at which the bottom-right is reached is the answer. O(n²).",
        signature=fn("shortestPathBinaryMatrix", [("grid", "int[][]")], "int"),
        samples=[
            ([[[0, 0], [1, 0]]], "Two steps: right, then diagonally or down gives 3 cells."),
            ([[[0, 1], [1, 0]]], "The diagonal move connects both corners: 2 cells."),
            ([[[1, 0], [0, 0]]], "The start is blocked."),
        ],
        hidden=_bmatrix_cases,
        reference='''
class Solution:
    def shortestPathBinaryMatrix(self, grid: List[List[int]]) -> int:
        n = len(grid)
        if grid[0][0] or grid[-1][-1]:
            return -1
        if n == 1:
            return 1
        seen = [[False] * n for _ in range(n)]
        seen[0][0] = True
        cur = [(0, 0)]
        dist = 1
        while cur:
            dist += 1
            nxt = []
            for r, c in cur:
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < n and 0 <= nc < n and not seen[nr][nc] and grid[nr][nc] == 0:
                            if nr == n - 1 and nc == n - 1:
                                return dist
                            seen[nr][nc] = True
                            nxt.append((nr, nc))
            cur = nxt
        return -1
''',
    ),
    problem(
        slug="open-the-lock",
        title="Open the Lock",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "string"],
        statement="""
A combination lock has four wheels, each showing a digit `0`-`9`. Turning a wheel one notch moves it to the next or previous digit, wrapping around (`9` to `0` and `0` to `9`). One turn changes exactly one wheel by one notch.

The lock starts at `"0000"`. Some wheel states in `deadends` jam the lock: once the lock shows one, it can no longer be turned.

Given the `target` state, return the fewest turns needed to reach it, or `-1` if it is unreachable. If the starting state is itself a dead end the answer is `-1`.
""",
        constraints="- `0 <= deadends.length <= 500`\n- Every string in `deadends` and `target` has exactly 4 digits.\n- `target` is not in `deadends`.\n- All strings in `deadends` are distinct.",
        hints=["Each state has 8 neighbours.", "BFS over at most 10,000 states gives shortest turn counts."],
        editorial="BFS from `0000`, treating dead ends as pre-visited. Each state generates 8 neighbours. O(10^4 · 8).",
        signature=fn("openLock", [("deadends", "string[]"), ("target", "string")], "int"),
        samples=[
            ([["0100", "1000"], "0200"], "Reach 0200 in 2 turns without touching a dead end."),
            ([["0000"], "1234"], "The lock starts in a dead end."),
        ],
        hidden=_lock_cases,
        reference='''
class Solution:
    def openLock(self, deadends: List[str], target: str) -> int:
        from collections import deque
        dead = set(deadends)
        if "0000" in dead:
            return -1
        if target == "0000":
            return 0
        seen = {"0000"}
        q = deque([("0000", 0)])
        while q:
            s, d = q.popleft()
            for i in range(4):
                x = int(s[i])
                for y in ((x + 1) % 10, (x - 1) % 10):
                    t = s[:i] + str(y) + s[i + 1:]
                    if t in seen or t in dead:
                        continue
                    if t == target:
                        return d + 1
                    seen.add(t)
                    q.append((t, d + 1))
        return -1
''',
    ),
    problem(
        slug="perfect-squares",
        title="Perfect Squares",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "math"],
        statement="Return the smallest number of perfect squares (`1, 4, 9, 16, ...`, repeats allowed) whose sum is exactly `n`.",
        constraints="- `1 <= n <= 10000`",
        hints=["best[i] = 1 + min(best[i - s*s]) over squares s*s <= i.", "The answer never exceeds 4."],
        editorial="Unbounded-knapsack style DP: `best[0] = 0`, and `best[i] = 1 + min(best[i - k*k])`. O(n·sqrt(n)).",
        signature=fn("numSquares", [("n", "int")], "int"),
        samples=[([13], "13 = 4 + 9."), ([1], "A single square.")],
        hidden=lambda rng: [[2], [3], [7], [16], [28], [6665], [9999], [10000], [7168], [rng.randint(5000, 10000)]],
        reference='''
class Solution:
    def numSquares(self, n: int) -> int:
        sq = [k * k for k in range(1, int(n ** 0.5) + 1)]
        best = [0] + [n] * n
        for i in range(1, n + 1):
            b = n
            for s in sq:
                if s > i:
                    break
                v = best[i - s] + 1
                if v < b:
                    b = v
            best[i] = b
        return best[n]
''',
    ),
    problem(
        slug="minimum-path-sum",
        title="Minimum Path Sum",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "grid"],
        statement="""
`grid` is an `m × n` matrix of non-negative integers. Starting in the top-left cell you walk to the bottom-right cell, each step moving one cell right or one cell down. The cost of a walk is the sum of all cells visited, including both ends.

Return the smallest possible cost.
""",
        constraints="- `1 <= m, n <= 200`\n- `0 <= grid[i][j] <= 100`",
        hints=["The best cost into a cell comes from the cell above or the cell to its left."],
        editorial="`cost[r][c] = grid[r][c] + min(cost[r-1][c], cost[r][c-1])`; a single rolling row suffices. O(m·n).",
        signature=fn("minPathSum", [("grid", "int[][]")], "int"),
        samples=[
            ([[[2, 1, 4], [3, 8, 1], [5, 1, 1]]], "Route 2 -> 1 -> 4 -> 1 -> 1 = 9."),
            ([[[7]]], "Single cell."),
        ],
        hidden=lambda rng: [
            [[[0]]], [[[1, 2, 3, 4]]], [[[1], [2], [3]]], [[[5, 5], [5, 5]]],
            [_grid_vals(rng, 8, 8, 20)], [_grid_vals(rng, 30, 50, 100)],
            [_grid_vals(rng, 200, 200, 100)], [_grid_vals(rng, 1, 200, 100)],
            [_grid_vals(rng, 200, 1, 100)], [[[0] * 200 for _ in range(200)]],
            [[[100] * 150 for _ in range(200)]],
        ],
        reference='''
class Solution:
    def minPathSum(self, grid: List[List[int]]) -> int:
        n = len(grid[0])
        row = [0] * n
        for r, line in enumerate(grid):
            for c, v in enumerate(line):
                if r == 0 and c == 0:
                    row[c] = v
                elif r == 0:
                    row[c] = row[c - 1] + v
                elif c == 0:
                    row[c] += v
                else:
                    row[c] = min(row[c], row[c - 1]) + v
        return row[-1]
''',
    ),
    problem(
        slug="maximal-square",
        title="Maximal Square",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "matrix"],
        statement="""
`matrix` is a rectangular grid of the characters `"0"` and `"1"`. Find the largest square sub-grid made up entirely of `"1"` cells and return its **area** (side length squared). If there is no `"1"`, return `0`.
""",
        constraints="- `1 <= rows, cols <= 200`\n- `matrix[i][j]` is `\"0\"` or `\"1\"`",
        hints=["Let side[r][c] be the biggest all-ones square whose bottom-right corner is (r, c).", "It depends on the three neighbours above, left and diagonal."],
        editorial="`side[r][c] = 1 + min(side[r-1][c], side[r][c-1], side[r-1][c-1])` for a `1` cell, else 0. Track the maximum. O(rows·cols).",
        signature=fn("maximalSquare", [("matrix", "char[][]")], "int"),
        samples=[
            ([[["1", "1", "0"], ["1", "1", "1"], ["0", "1", "1"]]], "A 2x2 block of ones: area 4."),
            ([[["0", "0"]]], "No ones."),
        ],
        hidden=lambda rng: [
            [[["0"]]], [[["1"]]], [[["1", "1", "1", "1"]]], [[["1"], ["1"], ["1"]]],
            [_char_matrix(rng, 10, 10, 0.8)], [_char_matrix(rng, 40, 60, 0.9)],
            [_char_matrix(rng, 200, 200, 0.97)], [_char_matrix(rng, 200, 200, 0.5)],
            [[["1"] * 200 for _ in range(200)]], [[["0"] * 200 for _ in range(200)]],
            [[["1" if (i + j) % 2 == 0 else "0" for j in range(150)] for i in range(200)]],
        ],
        reference='''
class Solution:
    def maximalSquare(self, matrix: List[List[str]]) -> int:
        cols = len(matrix[0])
        prev = [0] * (cols + 1)
        best = 0
        for line in matrix:
            cur = [0] * (cols + 1)
            for c in range(cols):
                if line[c] == "1":
                    v = min(prev[c], prev[c + 1], cur[c]) + 1
                    cur[c + 1] = v
                    if v > best:
                        best = v
            prev = cur
        return best * best
''',
    ),
    problem(
        slug="longest-palindromic-subsequence",
        title="Longest Palindromic Subsequence",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "string"],
        statement="""
Given a string `s`, return the length of its longest palindromic *subsequence*: characters taken in order (not necessarily adjacent) that read the same forwards and backwards.
""",
        constraints="- `1 <= s.length <= 800`\n- `s` consists of lowercase English letters.",
        hints=["Look at the two end characters of a window s[i..j].", "If they match, add 2 to the inner window; otherwise drop one end."],
        editorial="`dp[i][j] = dp[i+1][j-1] + 2` if `s[i] == s[j]`, else `max(dp[i+1][j], dp[i][j-1])`; base `dp[i][i] = 1`. O(n²) time, O(n) space with rolling rows.",
        signature=fn("longestPalindromeSubseq", [("s", "string")], "int"),
        samples=[(["xaybzax"], "Keeping x, a, z, a, x gives a palindrome of length 5."), (["abcd"], "Any single letter, length 1.")],
        hidden=lambda rng: [
            ["a"], ["ab"], ["aa"], ["abcde"], ["racecar"], ["a" * 800],
            [_pal_str(rng, 20, "abc")], [_pal_str(rng, 800, "ab")],
            [_pal_str(rng, 800, "abcdefghijklmnopqrstuvwxyz")], [_noisy_pal(rng, 800, "abcd")],
            ["ab" * 400],
        ],
        reference='''
class Solution:
    def longestPalindromeSubseq(self, s: str) -> int:
        n = len(s)
        prev = [0] * n  # dp[i+1][*]
        for i in range(n - 1, -1, -1):
            cur = [0] * n
            cur[i] = 1
            si = s[i]
            for j in range(i + 1, n):
                if s[j] == si:
                    cur[j] = prev[j - 1] + 2
                else:
                    a = prev[j]
                    b = cur[j - 1]
                    cur[j] = a if a > b else b
            prev = cur
        return prev[n - 1]
''',
    ),
    problem(
        slug="combinations",
        title="Combinations",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking"],
        statement="""
Given integers `n` and `k`, return every way to choose `k` distinct numbers from `1, 2, ..., n`. Each selection is a list; the order of the selections and of the numbers inside a selection does not matter, but no selection may appear twice.
""",
        constraints="- `1 <= n <= 20`\n- `1 <= k <= n`\n- The number of results `C(n, k)` is at most 7000.",
        hints=["Pick numbers in increasing order so each set is built once.", "Prune when too few numbers remain to fill the selection."],
        editorial="Backtracking with a start index: append `i`, recurse on `i + 1`, pop. Output size C(n, k) dominates the running time.",
        signature=fn("combine", [("n", "int"), ("k", "int")], "list<list<int>>"),
        samples=[([4, 3], "Choose 3 of 4: four selections."), ([2, 2], "Only [1, 2].")],
        hidden=lambda rng: [[1, 1], [4, 2], [5, 5], [6, 1], [7, 3], [12, 6], [15, 7], [20, 3], [20, 18], [18, 4], [14, 7]],
        checker="ANY_ORDER_NESTED",
        reference='''
class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        res = []
        cur = []
        def go(start):
            if len(cur) == k:
                res.append(cur[:])
                return
            for i in range(start, n - (k - len(cur)) + 2):
                cur.append(i)
                go(i + 1)
                cur.pop()
        go(1)
        return res
''',
    ),
    problem(
        slug="permutations-ii",
        title="Permutations II",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "duplicates"],
        statement="""
`nums` may contain repeated values. Return all *distinct* orderings of its elements: two orderings that read the same sequence of values count once. The orderings may be returned in any order.
""",
        constraints="- `1 <= nums.length <= 8`\n- `-10 <= nums[i] <= 10`\n- The number of distinct orderings is at most 5040.",
        hints=["Sort first so equal values are neighbours.", "When filling a position, skip a value if an equal earlier value is still unused."],
        editorial="Sort, then backtrack with a `used` array; skip `nums[i]` if `i > 0`, `nums[i] == nums[i-1]` and `nums[i-1]` is unused. Output-sensitive.",
        signature=fn("permuteUnique", [("nums", "int[]")], "list<list<int>>"),
        samples=[([[1, 1, 3]], "Three distinct orderings."), ([[5]], "One element.")],
        hidden=lambda rng: [
            [[0]], [[2, 2]], [[1, 2, 3]], [[3, 3, 0, 3]], [[7] * 8], [[-1, 2, -1, 2, -1]],
            [[1, 1, 2, 2, 3, 3, 4, 4]], [[0, 0, 0, 1, 1, 1, 2, 2]],
            [rng.sample(range(-10, 11), 7)], [[-3, -2, -1, 0, 1, 2, 3]], [[1, 1, 1, 2, 3, 4, 5]],
        ],
        checker="ANY_ORDER",
        reference='''
class Solution:
    def permuteUnique(self, nums: List[int]) -> List[List[int]]:
        nums = sorted(nums)
        n = len(nums)
        used = [False] * n
        cur = []
        res = []
        def go():
            if len(cur) == n:
                res.append(cur[:])
                return
            for i in range(n):
                if used[i] or (i and nums[i] == nums[i - 1] and not used[i - 1]):
                    continue
                used[i] = True
                cur.append(nums[i])
                go()
                cur.pop()
                used[i] = False
        go()
        return res
''',
    ),
]
