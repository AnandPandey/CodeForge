"""
Judged versions of NeetCode-list problems outside the NeetCode 150, written for
CodeForge (original statements; LeetCode-compatible signatures).
"""
from cf import problem, fn


def _obstacles(rng, r, c, p):
    g = [[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)]
    g[0][0] = 0
    g[-1][-1] = 0
    return [g]


def _points(rng, n, span):
    pts = set()
    while len(pts) < n:
        pts.add((rng.randint(-span, span), rng.randint(-span, span)))
    return [[list(p) for p in pts]]


def _line_points(rng, n):
    a, b = rng.randint(-5, 5), rng.randint(-50, 50)
    pts = {(x, a * x + b) for x in rng.sample(range(-1000, 1000), n)}
    while len(pts) < n + 40:
        pts.add((rng.randint(-10000, 10000), rng.randint(-10000, 10000)))
    return [[list(p) for p in pts]]


PROBLEMS = [
    problem(
        slug="n-queens-ii",
        title="N Queens II",
        difficulty="HARD",
        topics=["backtracking"],
        tags=["backtracking", "bitmask"],
        statement="Return the number of different ways to place `n` queens on an `n × n` chessboard so that no two queens attack each other (no shared row, column or diagonal).",
        constraints="- `1 <= n <= 9`",
        hints=["Place one queen per row.", "Track used columns and both diagonal directions; bitmasks make each check O(1)."],
        editorial="Row-by-row backtracking with three sets (or bitmasks) for columns, `r + c` diagonals and `r - c` diagonals.",
        signature=fn("totalNQueens", [("n", "int")], "int"),
        samples=[([4], "Two placements exist on a 4×4 board."), ([1], "One queen, one way.")],
        hidden=lambda rng: [[2], [3], [5], [6], [7], [8], [9]],
        reference='''
class Solution:
    def totalNQueens(self, n: int) -> int:
        full = (1 << n) - 1
        def go(cols, d1, d2):
            if cols == full:
                return 1
            total, free = 0, full & ~(cols | d1 | d2)
            while free:
                b = free & -free
                free ^= b
                total += go(cols | b, ((d1 | b) << 1) & full, (d2 | b) >> 1)
            return total
        return go(0, 0, 0)
''',
    ),
    problem(
        slug="unique-paths-ii",
        title="Unique Paths II",
        difficulty="MEDIUM",
        topics=["dynamic-programming"],
        tags=["dp", "grid"],
        statement="""
A robot starts in the top-left cell of an `m × n` grid and wants to reach the bottom-right cell, moving only right or down. Cells containing `1` are blocked; cells containing `0` are open.

Return how many distinct paths reach the destination. The answer is guaranteed to fit in a 32-bit signed integer.
""",
        constraints="- `1 <= m, n <= 100`\n- `obstacleGrid[i][j]` is `0` or `1`",
        hints=["paths[r][c] = paths[r-1][c] + paths[r][c-1] for open cells, 0 for blocked ones."],
        editorial="Bottom-up DP over the grid, or a single rolling row. O(m·n).",
        signature=fn("uniquePathsWithObstacles", [("obstacleGrid", "int[][]")], "int"),
        samples=[([[[0, 0, 0], [0, 1, 0], [0, 0, 0]]], "Go around the block on either side."), ([[[1]]], "The start itself is blocked.")],
        hidden=lambda rng: [[[[0]]], [[[0, 1]]], [[[0], [1]]], _obstacles(rng, 10, 10, 0.2), _obstacles(rng, 50, 50, 0.35), _obstacles(rng, 100, 100, 0.4), [[[0] * 17 for _ in range(17)]], [[[0, 0], [1, 1], [0, 0]]]],
        reference='''
class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: List[List[int]]) -> int:
        row = [0] * len(obstacleGrid[0])
        row[0] = 1
        for r in obstacleGrid:
            for c, cell in enumerate(r):
                if cell:
                    row[c] = 0
                elif c:
                    row[c] += row[c - 1]
        return row[-1]
''',
    ),
    problem(
        slug="max-points-on-a-line",
        title="Max Points on a Line",
        difficulty="HARD",
        topics=["math-geometry"],
        tags=["geometry", "hash-map", "gcd"],
        statement="`points` holds distinct integer points `[x, y]` in the plane. Return the largest number of them that lie on one straight line.",
        constraints="- `1 <= points.length <= 300`\n- `-10^4 <= x, y <= 10^4`\n- All points are distinct.",
        hints=["Fix one point and group the others by the direction to it.", "Represent a direction exactly as a reduced (dx, dy) pair using gcd — avoid floating point."],
        editorial="For each anchor, count normalized `(dx/g, dy/g)` directions with a canonical sign. The best count + 1 over all anchors is the answer. O(n² log C).",
        signature=fn("maxPoints", [("points", "int[][]")], "int"),
        samples=[([[[1, 1], [2, 2], [3, 3]]], "All three are on y = x."), ([[[1, 1], [3, 2], [5, 3], [4, 1], [2, 3], [1, 4]]], "Four of them share a line.")],
        hidden=lambda rng: [[[[0, 0]]], [[[0, 0], [5, 7]]], _points(rng, 20, 5), _points(rng, 300, 20), _line_points(rng, 150), _points(rng, 300, 10000), [[[0, i] for i in range(300)]]],
        reference='''
class Solution:
    def maxPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        if n <= 2:
            return n
        best = 1
        for i in range(n):
            count = Counter()
            for j in range(n):
                if i != j:
                    dx = points[j][0] - points[i][0]
                    dy = points[j][1] - points[i][1]
                    g = math.gcd(dx, dy)
                    dx, dy = dx // g, dy // g
                    if dx < 0 or (dx == 0 and dy < 0):
                        dx, dy = -dx, -dy
                    count[(dx, dy)] += 1
            best = max(best, max(count.values()) + 1)
        return best
''',
    ),
]
