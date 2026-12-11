"""
CodeForge original problems that have no equivalent in the NeetCode catalog.
(Originals that duplicated catalog problems were retired in favour of the
LeetCode-faithful versions, so each real problem exists only once.)
"""
from cf import problem, fn


def _parent_tree(rng, n, chain=False):
    parent = [-1] * n
    for i in range(1, n):
        parent[i] = i - 1 if chain else rng.randint(max(0, i - 50), i - 1)
    perm = list(range(n))
    rng.shuffle(perm)
    out = [0] * n
    for i in range(n):
        out[perm[i]] = -1 if parent[i] == -1 else perm[parent[i]]
    return out


def _tree_edges(rng, n):
    p = _parent_tree(rng, n)
    return [n, [[i, p[i]] for i in range(n) if p[i] != -1]]


def _words(rng, nw, nq, alpha="abc", maxlen=6):
    w = ["".join(rng.choice(alpha) for _ in range(rng.randint(1, maxlen))) for _ in range(nw)]
    q = ["".join(rng.choice(alpha) for _ in range(rng.randint(1, maxlen))) for _ in range(nq)]
    return [w, q]


def _network(rng, n, m, connected=True):
    edges = [[i, rng.randrange(i), rng.randint(1, 10000)] for i in range(1, n)] if connected else []
    edges += [[rng.randrange(n), rng.randrange(n), rng.randint(1, 10000)] for _ in range(m)]
    return [n, edges]


PROBLEMS = [
    problem(
        slug="tree-height",
        title="Tree Height from Parent Array",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "bfs"],
        statement="""
A rooted tree has `n` nodes labelled `0..n-1`. `parent[i]` is the parent of node `i`, and exactly one node (the root) has `parent = -1`.

Return the tree's height: the number of nodes on the longest path from the root down to a leaf.
""",
        constraints="- `1 <= n <= 3 * 10^4`\n- The input describes a single valid tree.",
        hints=["Build child lists, then go down level by level from the root.", "The tree can be a single long path — prefer an iterative traversal."],
        editorial="Build children lists and BFS from the root, counting levels. O(n).",
        signature=fn("treeHeight", [("parent", "int[]")], "int"),
        samples=[([[-1, 0, 0, 1, 3]], "Path 0 → 1 → 3 → 4 has 4 nodes."), ([[-1]], "A single node.")],
        hidden=lambda rng: [[[1, -1]], [_parent_tree(rng, 100)], [_parent_tree(rng, 1000)], [_parent_tree(rng, 30000)], [_parent_tree(rng, 30000, chain=True)]],
        reference='''
class Solution:
    def treeHeight(self, parent: List[int]) -> int:
        children = [[] for _ in parent]
        root = 0
        for i, p in enumerate(parent):
            if p == -1:
                root = i
            else:
                children[p].append(i)
        height, level = 0, [root]
        while level:
            height += 1
            level = [c for u in level for c in children[u]]
        return height
''',
    ),
    problem(
        slug="tree-diameter",
        title="Tree Diameter",
        difficulty="MEDIUM",
        topics=["trees", "graphs"],
        tags=["tree", "bfs"],
        statement="An undirected tree has `n` nodes `0..n-1` and `n - 1` edges given as `[u, v]` pairs. Return the number of **edges** on the longest simple path between any two nodes.",
        constraints="- `1 <= n <= 3 * 10^4`",
        hints=["Run a BFS from any node to find the farthest node x.", "The farthest node from x is at the diameter's distance."],
        editorial="Double BFS: the farthest node from an arbitrary start is one end of a diameter; the distance from it to its farthest node is the diameter. O(n).",
        signature=fn("treeDiameter", [("n", "int"), ("edges", "int[][]")], "int"),
        samples=[([5, [[0, 1], [1, 2], [1, 3], [3, 4]]], "Path 2-1-3-4 has 3 edges."), ([1, []], "One node, no edges.")],
        hidden=lambda rng: [[2, [[0, 1]]], _tree_edges(rng, 50), _tree_edges(rng, 5000), _tree_edges(rng, 30000), [6, [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5]]]],
        reference='''
class Solution:
    def treeDiameter(self, n: int, edges: List[List[int]]) -> int:
        g = [[] for _ in range(n)]
        for u, v in edges:
            g[u].append(v)
            g[v].append(u)
        def bfs(s):
            d = [-1] * n
            d[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                for w in g[u]:
                    if d[w] < 0:
                        d[w] = d[u] + 1
                        q.append(w)
            far = max(range(n), key=lambda i: d[i])
            return far, d[far]
        x, _ = bfs(0)
        return bfs(x)[1]
''',
    ),
    problem(
        slug="prefix-counter",
        title="Prefix Counter",
        difficulty="MEDIUM",
        topics=["tries"],
        tags=["trie", "string"],
        statement="For each string in `queries`, count how many strings in `words` start with it (a word counts as starting with itself; duplicates in `words` count separately). Return the counts in query order.",
        constraints="- `1 <= words.length, queries.length <= 2 * 10^4`\n- Strings have length 1..20 and use lowercase letters.",
        hints=["Insert every word into a trie and store, at each node, how many words pass through it."],
        editorial="Trie with a pass-through counter per node. Each query walks its characters and reads the counter (0 if the path breaks).",
        signature=fn("countPrefixes", [("words", "string[]"), ("queries", "string[]")], "int[]"),
        samples=[([["apple", "app", "apply", "bat"], ["app", "ba", "c"]], "\"app\" prefixes three words."), ([["a", "a"], ["a"]], "Duplicates count twice.")],
        hidden=lambda rng: [_words(rng, 5, 5), _words(rng, 1000, 1000), _words(rng, 20000, 20000, "abcdefghij", 20), _words(rng, 20000, 20000, "ab", 12), [["z"], ["zz", "z", "a"]]],
        reference='''
class Solution:
    def countPrefixes(self, words: List[str], queries: List[str]) -> List[int]:
        root = {}
        for w in words:
            node = root
            for c in w:
                node = node.setdefault(c, {})
                node["#"] = node.get("#", 0) + 1
        out = []
        for q in queries:
            node = root
            for c in q:
                if c not in node:
                    node = None
                    break
                node = node[c]
            out.append(0 if node is None else node.get("#", 0))
        return out
''',
    ),
    problem(
        slug="cheapest-network",
        title="Cheapest Connecting Network",
        difficulty="MEDIUM",
        topics=["advanced-graphs"],
        tags=["minimum-spanning-tree", "union-find"],
        statement="`n` offices `0..n-1` can be linked by cables. Each `[u, v, cost]` in `options` is a possible two-way cable. Return the minimum total cost to connect every office (directly or through other offices), or `-1` if that is impossible.",
        constraints="- `1 <= n <= 10^4`\n- `0 <= options.length <= 3 * 10^4`\n- `1 <= cost <= 10^4`",
        hints=["This is a minimum spanning tree.", "Take the cheapest cables first, skipping any that would close a cycle (union-find)."],
        editorial="Kruskal's algorithm with union-find; if fewer than n-1 cables are taken, the offices cannot all be connected. O(m log m).",
        signature=fn("minCost", [("n", "int"), ("options", "int[][]")], "int"),
        samples=[([4, [[0, 1, 3], [1, 2, 1], [0, 2, 2], [2, 3, 5]]], "Use 1-2 (1), 0-2 (2) and 2-3 (5)."), ([3, [[0, 1, 4]]], "Office 2 cannot be reached.")],
        hidden=lambda rng: [[1, []], _network(rng, 50, 200), _network(rng, 1000, 1500, connected=False), _network(rng, 10000, 15000), _network(rng, 10000, 20000), [2, [[0, 0, 5]]]],
        reference='''
class Solution:
    def minCost(self, n: int, options: List[List[int]]) -> int:
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        total = used = 0
        for u, v, c in sorted(options, key=lambda e: e[2]):
            a, b = find(u), find(v)
            if a != b:
                parent[a] = b
                total += c
                used += 1
        return total if used == n - 1 else -1
''',
    ),
]
