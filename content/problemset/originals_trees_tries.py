"""
CodeForge originals: trees and tries (batch 1).
"""
from cf import problem, fn, cls, ints, distinct, random_tree, bst, chain_tree


# ---------------------------------------------------------------------------
# generators
# ---------------------------------------------------------------------------
def _parent_tree(rng, n, mode="rand"):
    """Parent array with shuffled labels. mode: rand (local), chain, star, wide."""
    par = [-1] * n
    for i in range(1, n):
        if mode == "chain":
            par[i] = i - 1
        elif mode == "star":
            par[i] = 0
        elif mode == "wide":
            par[i] = rng.randint(0, i - 1)
        else:
            par[i] = rng.randint(max(0, i - 40), i - 1)
    perm = list(range(n))
    rng.shuffle(perm)
    out = [0] * n
    for i in range(n):
        out[perm[i]] = -1 if par[i] == -1 else perm[par[i]]
    return out


def _edge_tree(rng, n, mode="rand"):
    p = _parent_tree(rng, n, mode)
    edges = []
    for i in range(n):
        if p[i] != -1:
            edges.append([i, p[i]] if rng.random() < 0.5 else [p[i], i])
    rng.shuffle(edges)
    return edges


def _str(rng, alpha, lo, hi):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def _word_list(rng, n, alpha, lo, hi):
    return [_str(rng, alpha, lo, hi) for _ in range(n)]


def _prefix_queries(rng, words, n, alpha, extra_max=3):
    out = []
    for _ in range(n):
        w = rng.choice(words)
        r = rng.random()
        if r < 0.5:
            out.append(w[: rng.randint(1, len(w))])
        elif r < 0.8:
            out.append(w + _str(rng, alpha, 1, extra_max))
        else:
            out.append(_str(rng, alpha, 1, 8))
    return out


def _suggest_ops(rng, n, alpha, pool_size, maxlen):
    pool = [_str(rng, alpha, 1, maxlen) for _ in range(pool_size)]
    ops, args = ["AutoSuggest"], [[]]
    for _ in range(n):
        if rng.random() < 0.55:
            ops.append("record")
            args.append([rng.choice(pool)])
        else:
            w = rng.choice(pool)
            ops.append("best")
            if rng.random() < 0.85:
                args.append([w[: rng.randint(1, len(w))]])
            else:
                args.append([_str(rng, alpha, 1, 6)])
    return [ops, args]


def _tag_ops(rng, n, alpha, maxlen):
    ops, args = ["TagRegistry"], [[]]
    pool = [_str(rng, alpha, 1, maxlen) for _ in range(max(10, n // 6))]
    live = []
    for _ in range(n):
        r = rng.random()
        t = rng.choice(pool)
        if r < 0.3:
            ops.append("register")
            args.append([t])
            live.append(t)
        elif r < 0.45:
            ops.append("unregister")
            args.append([rng.choice(live) if live and rng.random() < 0.7 else t])
        elif r < 0.75:
            ops.append("countUnder")
            args.append([t[: rng.randint(1, len(t))]])
        else:
            ops.append("hasAncestor")
            args.append([t])
    return [ops, args]


PROBLEMS = [
    # ------------------------------------------------------------------ trees
    problem(
        slug="leaf-depth-weighted-sum",
        title="Leaf Depth Weighted Sum",
        difficulty="EASY",
        topics=["trees"],
        tags=["binary-tree", "dfs"],
        statement="""
A binary tree is used to model a sprinkler layout: every **leaf** (a node with no children) is a sprinkler head, and its value is its water pressure. The root sits at depth `1`, its children at depth `2`, and so on.

Return the sum over all leaves of `value * depth`. An empty tree gives `0`.
""",
        constraints="- `0 <= number of nodes <= 10^4`\n- `-100 <= node.val <= 100`\n- The tree may be a single long path.",
        hints=["Carry the current depth along with each node while you traverse.", "A node is a leaf only when both children are missing. Use an explicit stack to survive very deep trees."],
        editorial="Traverse with an explicit stack of (node, depth) pairs. When a node has no children add val * depth to the running total; otherwise push its existing children with depth + 1. O(n) time, O(h) extra space. The answer can exceed 32 bits on a long path, so it is returned as a `long`.",
        signature=fn("leafDepthSum", [("root", "TreeNode")], "long"),
        samples=[
            ([[3, 9, 20, None, None, 15, 7]], "Leaves: 9 at depth 2, 15 and 7 at depth 3: 18 + 45 + 21 = 84."),
            ([[5]], "A lone root is a leaf at depth 1."),
        ],
        hidden=lambda rng: [
            [[]],
            [[-7]],
            [[1, 2, None, 3]],
            [random_tree(rng, 15)],
            [random_tree(rng, 500)],
            [bst(rng, distinct(rng, 3000, -100000, 100000))],
            [random_tree(rng, 10000)],
            [chain_tree(ints(rng, 10000, -100, 100), "r")],
            [chain_tree([100] * 10000, "l")],
        ],
        reference='''
class Solution:
    def leafDepthSum(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        total = 0
        stack = [(root, 1)]
        while stack:
            node, d = stack.pop()
            if node.left is None and node.right is None:
                total += node.val * d
                continue
            if node.left:
                stack.append((node.left, d + 1))
            if node.right:
                stack.append((node.right, d + 1))
        return total
''',
    ),
    problem(
        slug="level-widths-from-parents",
        title="Level Widths from Parent Array",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "bfs"],
        statement="""
A company hierarchy has `n` people labelled `0..n-1`. `parent[i]` is the manager of person `i`; the single person with `parent[i] = -1` is the boss (the boss is not necessarily person `0`).

Return an array `w` where `w[d]` is the number of people exactly `d` levels below the boss (`w[0] = 1`). The array stops at the deepest level.
""",
        constraints="- `1 <= n <= 3 * 10^4`\n- `parent` describes one valid rooted tree.",
        hints=["Find the boss first, then walk down level by level.", "Hierarchies can be a single chain of 30,000 people; avoid recursion."],
        editorial="Build child lists, then run a breadth-first search that processes one whole level at a time, recording the size of each level. O(n).",
        signature=fn("levelWidths", [("parent", "int[]")], "int[]"),
        samples=[
            ([[-1, 0, 0, 1, 1, 2]], "Level 0: {0}; level 1: {1, 2}; level 2: {3, 4, 5}."),
            ([[1, -1, 1]], "Person 1 is the boss with two direct reports."),
        ],
        hidden=lambda rng: [
            [[-1]],
            [[-1, 0]],
            [_parent_tree(rng, 20)],
            [_parent_tree(rng, 300, "wide")],
            [_parent_tree(rng, 5000)],
            [_parent_tree(rng, 30000, "star")],
            [_parent_tree(rng, 30000, "chain")],
            [_parent_tree(rng, 30000)],
            [_parent_tree(rng, 30000, "wide")],
        ],
        reference='''
class Solution:
    def levelWidths(self, parent: List[int]) -> List[int]:
        children = [[] for _ in parent]
        root = 0
        for i, p in enumerate(parent):
            if p == -1:
                root = i
            else:
                children[p].append(i)
        out = []
        level = [root]
        while level:
            out.append(len(level))
            level = [c for u in level for c in children[u]]
        return out
''',
    ),
    problem(
        slug="evenly-split-nodes",
        title="Evenly Split Nodes",
        difficulty="EASY",
        topics=["trees"],
        tags=["binary-tree", "subtree-size"],
        statement="""
Call a node **evenly split** if its left subtree and its right subtree contain exactly the same number of nodes (a missing child counts as a subtree with `0` nodes, so every leaf is evenly split).

Return how many nodes of the tree are evenly split. An empty tree has `0`.
""",
        constraints="- `0 <= number of nodes <= 10^4`\n- `-1000 <= node.val <= 1000`\n- The tree may be a single long path.",
        hints=["You need the size of both subtrees at every node: compute sizes bottom-up.", "Visit nodes in a preorder list and then process that list in reverse so children are finished before parents."],
        editorial="Collect nodes in preorder with a stack, then walk the list backwards computing size = left + right + 1, counting nodes where left == right. O(n) time and no recursion.",
        signature=fn("countEvenlySplit", [("root", "TreeNode")], "int"),
        samples=[
            ([[1, 2, 3, 4]], "Node 4 and node 3 are leaves (0 = 0). Node 2 has sizes 1 and 0; the root has sizes 2 and 1. Answer 2."),
            ([[]], "Empty tree."),
        ],
        hidden=lambda rng: [
            [[7]],
            [[1, 2, 3]],
            [random_tree(rng, 20, -1000, 1000)],
            [random_tree(rng, 600, -1000, 1000)],
            [bst(rng, distinct(rng, 2000, -1000, 1000))],
            [random_tree(rng, 10000, -1000, 1000)],
            [chain_tree(ints(rng, 10000, -1000, 1000), "r")],
            [chain_tree(ints(rng, 9999, -1000, 1000), "l")],
        ],
        reference='''
class Solution:
    def countEvenlySplit(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        order = []
        stack = [root]
        while stack:
            node = stack.pop()
            order.append(node)
            if node.left:
                stack.append(node.left)
            if node.right:
                stack.append(node.right)
        size = {}
        count = 0
        for node in reversed(order):
            a = size[node.left] if node.left else 0
            b = size[node.right] if node.right else 0
            size[node] = a + b + 1
            if a == b:
                count += 1
        return count
''',
    ),
    problem(
        slug="bst-rank-queries",
        title="BST Rank Queries",
        difficulty="MEDIUM",
        topics=["trees", "binary-search"],
        tags=["bst", "inorder", "binary-search"],
        statement="""
You are given a binary search tree with **distinct** values and a list of `queries`. For each query `q`, report how many nodes in the tree have a value strictly smaller than `q`.

Return the answers in the same order as the queries.
""",
        constraints="- `0 <= number of nodes <= 10^4`\n- `1 <= queries.length <= 2 * 10^4`\n- `-10^5 <= node.val, queries[i] <= 10^5`\n- The tree may be a single long path.",
        hints=["An inorder traversal of a BST lists its values in sorted order.", "Once the values are sorted, each query is a binary search; asking every query by walking the whole tree is too slow."],
        editorial="Iterative inorder traversal produces a sorted array. For each query the answer is `bisect_left(sorted_values, q)`. O((n + q) log n).",
        signature=fn("countBelow", [("root", "TreeNode"), ("queries", "int[]")], "int[]"),
        samples=[
            ([[8, 3, 10, 1, 6, None, 14], [6, 0, 15, 9]], "Values are 1,3,6,8,10,14. Smaller than 6: two; than 0: none; than 15: all six; than 9: four."),
            ([[], [4]], "An empty tree has nothing below any query."),
        ],
        hidden=lambda rng: [
            [[2], [2, 1, 3]],
            [bst(rng, distinct(rng, 15, -50, 50)), ints(rng, 30, -60, 60)],
            [bst(rng, distinct(rng, 500, -1000, 1000)), ints(rng, 500, -1100, 1100)],
            [bst(rng, distinct(rng, 10000, -100000, 100000)), ints(rng, 20000, -100000, 100000)],
            [chain_tree(sorted(distinct(rng, 10000, -100000, 100000)), "r"), ints(rng, 20000, -100000, 100000)],
            [chain_tree(sorted(distinct(rng, 10000, -100000, 100000), reverse=True), "l"), ints(rng, 20000, -100000, 100000)],
            [[], ints(rng, 5, -5, 5)],
            [bst(rng, distinct(rng, 1000, -100000, 100000)), [-100000, 100000] * 100],
        ],
        reference='''
class Solution:
    def countBelow(self, root: Optional[TreeNode], queries: List[int]) -> List[int]:
        vals = []
        stack = []
        cur = root
        while cur or stack:
            while cur:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            vals.append(cur.val)
            cur = cur.right
        import bisect
        return [bisect.bisect_left(vals, q) for q in queries]
''',
    ),
    problem(
        slug="quiet-cut-links",
        title="Quiet Cut Links",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "subtree-sum"],
        statement="""
A power grid is a tree of `n` stations labelled `0..n-1`. `parent[i]` is the station that feeds station `i` (`-1` for the single root station). Station `i` consumes `load[i]` units.

If you cut the link between a station and its parent, the grid splits into two parts. A cut is **quiet** if the total loads of the two parts differ by at most `tolerance`.

Return how many of the `n - 1` links give a quiet cut.
""",
        constraints="- `1 <= n <= 3 * 10^4`\n- `1 <= load[i] <= 1000`\n- `0 <= tolerance <= 3 * 10^7`\n- `parent` describes one valid rooted tree.",
        hints=["Cutting the link above node `v` separates exactly the subtree of `v` from everything else.", "If `S(v)` is the subtree load and `T` the total, the difference is `|T - 2 * S(v)|`. Compute all `S(v)` in one bottom-up pass; trying every cut separately is too slow."],
        editorial="Order the nodes by BFS from the root, then add each node's load into its parent in reverse order to get subtree sums. Count non-root nodes with |T - 2 S(v)| <= tolerance. O(n).",
        signature=fn("quietCuts", [("parent", "int[]"), ("load", "int[]"), ("tolerance", "int")], "int"),
        samples=[
            ([[-1, 0, 0, 1], [1, 4, 3, 2], 4], "Total 10. Subtree loads: node 1 = 6 (diff 2), node 2 = 3 (diff 4), node 3 = 2 (diff 6). Two cuts qualify."),
            ([[-1], [5], 100], "No links, no cuts."),
        ],
        hidden=lambda rng: (lambda mk: [
            [[-1], [7], 0],
            [[-1, 0], [3, 3], 0],
            [_parent_tree(rng, 30), ints(rng, 30, 1, 1000), 200],
            [_parent_tree(rng, 1000), ints(rng, 1000, 1, 1000), 5000],
            [_parent_tree(rng, 5000, "wide"), ints(rng, 5000, 1, 3), 0],
            mk(30000, "rand", 0),
            mk(30000, "chain", 1000),
            mk(30000, "wide", 2000000),
            mk(30000, "star", 30000000),
        ])(lambda n, mode, tol: [_parent_tree(rng, n, mode), ints(rng, n, 1, 1000), tol]),
        reference='''
class Solution:
    def quietCuts(self, parent: List[int], load: List[int], tolerance: int) -> int:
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
        sub = list(load)
        for u in reversed(order):
            if parent[u] != -1:
                sub[parent[u]] += sub[u]
        total = sub[root]
        return sum(1 for v in range(n) if v != root and abs(total - 2 * sub[v]) <= tolerance)
''',
    ),
    problem(
        slug="courier-pairs-at-distance",
        title="Courier Pairs at Exact Distance",
        difficulty="MEDIUM",
        topics=["trees", "dynamic-programming"],
        tags=["tree", "tree-dp", "counting"],
        statement="""
A village road network is a tree with `n` houses `0..n-1` and `n - 1` two-way roads given as `[u, v]` pairs (each road has length 1).

A courier route is **exact** if it joins two different houses whose distance (number of roads on the unique path between them) is exactly `k`. Return how many unordered pairs of houses form an exact route.
""",
        constraints="- `1 <= n <= 2 * 10^4`\n- `1 <= k <= 40`\n- The edges form a single tree.",
        hints=["Root the tree. For each node keep `cnt[d]`, the number of nodes exactly `d` steps below it.", "When you merge a child into its parent, the pairs that meet at the parent are those with depths `i` (already merged) and `k - 1 - i` (in the child). Checking all pairs of houses with BFS is too slow."],
        editorial="Root at 0, order nodes by BFS and process in reverse. For node u with a new child c, add sum over i of cnt[u][i] * cnt[c][k-1-i] to the answer (the path passes through u), then shift cnt[c] by one level into cnt[u]. O(n * k).",
        signature=fn("countCourierPairs", [("n", "int"), ("edges", "int[][]"), ("k", "int")], "int"),
        samples=[
            ([5, [[0, 1], [1, 2], [2, 3], [1, 4]], 2], "Pairs at distance 2: (0,2), (0,4), (2,4), (1,3)."),
            ([3, [[0, 1], [1, 2]], 3], "The longest path has only 2 roads."),
        ],
        hidden=lambda rng: [
            [1, [], 1],
            [2, [[1, 0]], 1],
            [12, _edge_tree(rng, 12), 3],
            [200, _edge_tree(rng, 200, "wide"), 4],
            [3000, _edge_tree(rng, 3000), 10],
            [20000, _edge_tree(rng, 20000, "chain"), 40],
            [20000, _edge_tree(rng, 20000, "star"), 2],
            [20000, _edge_tree(rng, 20000), 25],
            [20000, _edge_tree(rng, 20000, "wide"), 7],
        ],
        reference='''
class Solution:
    def countCourierPairs(self, n: int, edges: List[List[int]], k: int) -> int:
        g = [[] for _ in range(n)]
        for u, v in edges:
            g[u].append(v)
            g[v].append(u)
        par = [-1] * n
        order = [0]
        seen = [False] * n
        seen[0] = True
        for u in order:
            for w in g[u]:
                if not seen[w]:
                    seen[w] = True
                    par[w] = u
                    order.append(w)
        cnt = [[0] * (k + 1) for _ in range(n)]
        for u in range(n):
            cnt[u][0] = 1
        pairs = 0
        for c in reversed(order):
            u = par[c]
            if u == -1:
                continue
            cu, cc = cnt[u], cnt[c]
            for i in range(k):
                pairs += cu[i] * cc[k - 1 - i]
            for j in range(k):
                cu[j + 1] += cc[j]
        return pairs
''',
    ),
    problem(
        slug="subtree-value-threshold-counts",
        title="Subtree Value Threshold Counts",
        difficulty="HARD",
        topics=["trees", "binary-search"],
        tags=["tree", "euler-tour", "offline", "fenwick-tree"],
        statement="""
A rooted tree has `n` nodes `0..n-1`; `parent[i]` is the parent of node `i` (`-1` for the root) and node `i` carries `value[i]`.

Each query is `[u, x]` and asks: among the nodes in the subtree of `u` (including `u`), how many have a value **less than or equal to** `x`?

Return the answers in query order.
""",
        constraints="- `1 <= n <= 3 * 10^4`\n- `1 <= queries.length <= 3 * 10^4`\n- `-10^6 <= value[i], x <= 10^6`\n- `parent` describes one valid rooted tree; it may be a single path of depth `n`.",
        hints=["Flatten the tree with a preorder numbering so every subtree becomes one contiguous range.", "Now each query is a range count with a value threshold. Sort nodes and queries by value and answer offline with a Fenwick tree, inserting nodes as the threshold grows."],
        editorial="Number nodes in preorder (tin) and compute subtree sizes; the subtree of u is the range [tin[u], tin[u] + size[u] - 1]. Sort nodes by value and queries by x; sweep the queries in increasing x, activating every node with value <= x in a Fenwick tree indexed by tin, then answer with a range sum. O((n + q) log n); a per-query subtree scan is O(n q) and far too slow.",
        signature=fn("subtreeCounts", [("parent", "int[]"), ("value", "int[]"), ("queries", "int[][]")], "int[]"),
        samples=[
            ([[-1, 0, 0, 1], [5, 2, 9, 4], [[0, 4], [1, 3], [2, 8], [3, 4]]], "Subtree of 0 = {5,2,9,4}: values <= 4 are 2 and 4. Subtree of 1 = {2,4}: only 2 is <= 3. Subtree of 2 = {9}. Subtree of 3 = {4}."),
            ([[-1], [0], [[0, -1], [0, 0]]], "A single node with value 0."),
        ],
        hidden=lambda rng: (lambda mk: [
            [[-1], [3], [[0, 3]]],
            mk(25, "rand", 10, 30),
            mk(500, "wide", 1000, 1000),
            mk(2000, "rand", 5, 2000),
            mk(30000, "rand", 1000000, 30000),
            mk(30000, "chain", 1000000, 30000),
            mk(30000, "wide", 1000000, 30000),
            mk(30000, "star", 3, 30000),
        ])(lambda n, mode, vr, q: (lambda p: [p, ints(rng, n, -vr, vr), [[rng.randrange(n), rng.randint(-vr, vr)] for _ in range(q)]])(_parent_tree(rng, n, mode))),
        reference='''
class Solution:
    def subtreeCounts(self, parent: List[int], value: List[int], queries: List[List[int]]) -> List[int]:
        n = len(parent)
        children = [[] for _ in range(n)]
        root = 0
        for i, p in enumerate(parent):
            if p == -1:
                root = i
            else:
                children[p].append(i)
        order = []
        stack = [root]
        while stack:
            u = stack.pop()
            order.append(u)
            stack.extend(children[u])
        tin = [0] * n
        for i, u in enumerate(order):
            tin[u] = i
        size = [1] * n
        for u in reversed(order):
            if parent[u] != -1:
                size[parent[u]] += size[u]
        bit = [0] * (n + 1)
        def add(i):
            while i <= n:
                bit[i] += 1
                i += i & -i
        def pref(i):
            s = 0
            while i > 0:
                s += bit[i]
                i -= i & -i
            return s
        byval = sorted(range(n), key=lambda i: value[i])
        res = [0] * len(queries)
        ptr = 0
        for qi in sorted(range(len(queries)), key=lambda i: queries[i][1]):
            u, x = queries[qi]
            while ptr < n and value[byval[ptr]] <= x:
                add(tin[byval[ptr]] + 1)
                ptr += 1
            res[qi] = pref(tin[u] + size[u]) - pref(tin[u])
        return res
''',
    ),
    # ----------------------------------------------------------------- tries
    problem(
        slug="shared-prefix-lengths",
        title="Shared Prefix Lengths",
        difficulty="EASY",
        topics=["tries"],
        tags=["trie", "string"],
        statement="""
A search box compares what a user types with a dictionary of `words`. For every string in `queries`, find the longest prefix of the query that is also a prefix of **at least one** dictionary word, and report its length (`0` if even the first letter matches nothing).

Return the lengths in query order.
""",
        constraints="- `1 <= words.length, queries.length <= 2 * 10^4`\n- Each string has length `1..30` and uses lowercase letters.",
        hints=["Put every word into a trie; a path in the trie is exactly a prefix of some word.", "For each query walk down the trie until a letter has no edge."],
        editorial="Insert all words into a trie. For a query, follow its letters from the root and stop at the first missing edge; the number of steps taken is the answer. O(total characters).",
        signature=fn("sharedPrefixLengths", [("words", "string[]"), ("queries", "string[]")], "int[]"),
        samples=[
            ([["tomato", "tower", "tango"], ["tow", "toy", "xyz", "tango!"]], "\"tow\" is a prefix of tower (3); \"toy\" shares \"to\" (2); nothing starts with x (0); \"tango\" is shared, then \"!\" breaks (5)."),
            ([["a"], ["a", "aa", "b"]], "Only the single letter a exists."),
        ],
        hidden=lambda rng: (lambda mk: [
            [["z"], ["z"]],
            mk(8, 8, "ab", 1, 5),
            mk(200, 200, "abc", 1, 8),
            mk(3000, 3000, "abcdefghijklmnopqrstuvwxyz", 1, 30),
            mk(20000, 20000, "ab", 1, 30),
            mk(20000, 20000, "abcdefghij", 20, 30),
            [["a" * 30] * 5, ["a" * 30, "a" * 29 + "b", "b"]],
        ])(lambda nw, nq, alpha, lo, hi: (lambda w: [w, _prefix_queries(rng, w, nq, alpha, 3)])(_word_list(rng, nw, alpha, lo, hi))),
        reference='''
class Solution:
    def sharedPrefixLengths(self, words: List[str], queries: List[str]) -> List[int]:
        root = {}
        for w in words:
            node = root
            for c in w:
                node = node.setdefault(c, {})
        out = []
        for q in queries:
            node = root
            steps = 0
            for c in q:
                node = node.get(c)
                if node is None:
                    break
                steps += 1
            out.append(steps)
        return out
''',
    ),
    problem(
        slug="autosuggest-most-used-word",
        title="Autosuggest Most Used Word",
        difficulty="MEDIUM",
        topics=["tries"],
        tags=["trie", "design", "string"],
        statement="""
Build the suggestion engine of a keyboard. Implement `AutoSuggest`:

- `AutoSuggest()` creates an engine that has seen no words.
- `record(word)` notes that the user typed `word` once more.
- `best(prefix)` returns the word that starts with `prefix` and has been recorded the **most times**. If several words tie, return the lexicographically smallest of them. If no recorded word starts with `prefix`, return the empty string.

A word starts with itself. Tests list the operations and their arguments; the expected output lists each operation's return value (`null` for operations that return nothing).
""",
        constraints="- `1 <= word.length, prefix.length <= 20`, lowercase letters only.\n- At most `3 * 10^4` calls in total.",
        hints=["Counting words is easy with a hash map; the hard part is answering `best` without scanning every word.", "Store at every trie node the best word of its subtree. A recorded word can only improve the champion of the nodes on its own path."],
        editorial="Keep a hash map of usage counts and a trie where each node stores its current champion (count, word). When `word` is recorded, its count grows by one; walk its path and replace a node's champion if the word now beats it (higher count, or equal count and smaller spelling). Counts only grow, so no other node can be invalidated. Both operations cost O(length).",
        signature=cls("AutoSuggest", [], [("record", [("word", "string")], "void"), ("best", [("prefix", "string")], "string")]),
        samples=[
            ([["AutoSuggest", "record", "record", "record", "best", "best", "best"], [[], ["tea"], ["ten"], ["ten"], ["te"], ["tea"], ["x"]]],
             "\"ten\" was used twice and \"tea\" once, so best(\"te\") is \"ten\"; best(\"tea\") is \"tea\"; nothing starts with x."),
            ([["AutoSuggest", "record", "record", "best"], [[], ["tea"], ["ten"], ["t"]]],
             "A tie is broken alphabetically."),
        ],
        hidden=lambda rng: [
            [["AutoSuggest", "best", "record", "best", "best"], [[], ["a"], ["a"], ["a"], ["aa"]]],
            _suggest_ops(rng, 30, "ab", 8, 3),
            _suggest_ops(rng, 400, "abc", 40, 5),
            _suggest_ops(rng, 3000, "abcdefghijklmnopqrstuvwxyz", 300, 8),
            _suggest_ops(rng, 30000, "abc", 2000, 12),
            _suggest_ops(rng, 30000, "ab", 500, 20),
            _suggest_ops(rng, 30000, "abcdefghijklmnopqrstuvwxyz", 20000, 20),
        ],
        reference='''
class AutoSuggest:
    def __init__(self):
        self.root = {}
        self.cnt = {}

    def record(self, word: str) -> None:
        c = self.cnt.get(word, 0) + 1
        self.cnt[word] = c
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
            cur = node.get("*")
            if cur is None or c > cur[0] or (c == cur[0] and word < cur[1]):
                node["*"] = (c, word)

    def best(self, prefix: str) -> str:
        node = self.root
        for ch in prefix:
            node = node.get(ch)
            if node is None:
                return ""
        return node["*"][1]
''',
    ),
    problem(
        slug="pairwise-prefix-total",
        title="Pairwise Prefix Total",
        difficulty="MEDIUM",
        topics=["tries"],
        tags=["trie", "counting", "string"],
        statement="""
For two strings, their *affinity* is the length of their longest common prefix. Given a list of `words`, return the sum of the affinities over **all pairs of positions** `i < j`. Equal words at different positions form a pair like any other.
""",
        constraints="- `1 <= words.length <= 2 * 10^4`\n- `1 <= words[i].length <= 30`, lowercase letters only.",
        hints=["A pair with affinity `L` shares exactly `L` trie nodes on the way down from the root.", "So the total is the sum, over trie nodes, of the number of pairs of words passing through that node. Comparing every pair of words is too slow."],
        editorial="Insert words one at a time into a trie that stores a pass-through counter. Before incrementing a node's counter, add it to the answer: it equals the number of earlier words sharing that prefix, so each pair is counted once per shared prefix letter, i.e. LCP times. O(total characters). The result may exceed 32 bits, so it is a `long`.",
        signature=fn("prefixAffinityTotal", [("words", "string[]")], "long"),
        samples=[
            ([["car", "cart", "cat"]], "LCP(car,cart)=3, LCP(car,cat)=2, LCP(cart,cat)=2; total 7."),
            ([["ab", "ab", "ab"]], "Three pairs, each with affinity 2."),
        ],
        hidden=lambda rng: [
            [["solo"]],
            [["a", "b"]],
            [_word_list(rng, 10, "ab", 1, 4)],
            [_word_list(rng, 300, "abc", 1, 10)],
            [_word_list(rng, 5000, "abcdefghijklmnopqrstuvwxyz", 1, 30)],
            [_word_list(rng, 20000, "ab", 1, 30)],
            [["z" * 30] * 20000],
            [_word_list(rng, 20000, "ab", 25, 30)],
        ],
        reference='''
class Solution:
    def prefixAffinityTotal(self, words: List[str]) -> int:
        root = {}
        total = 0
        for w in words:
            node = root
            for c in w:
                node = node.setdefault(c, {})
                k = node.get("#", 0)
                total += k
                node["#"] = k + 1
        return total
''',
    ),
    problem(
        slug="tag-registry-hierarchy",
        title="Tag Registry Hierarchy",
        difficulty="MEDIUM",
        topics=["tries"],
        tags=["trie", "design", "string"],
        statement="""
A content system lets editors register tags such as `news` or `newsfeed`. Implement `TagRegistry`:

- `TagRegistry()` creates an empty registry.
- `register(tag)` adds `tag`. Returns `true` if it was not registered at that moment, `false` if it already was.
- `unregister(tag)` removes `tag`. Returns `true` if it was registered, `false` otherwise.
- `countUnder(prefix)` returns how many **currently registered** tags start with `prefix` (a tag starts with itself).
- `hasAncestor(tag)` returns `true` if some currently registered tag is a **proper** prefix of `tag` (shorter, and equal to its beginning). `tag` itself need not be registered.

Tests list the operations and their arguments; the expected output lists each operation's return value.
""",
        constraints="- `1 <= tag.length, prefix.length <= 30`, lowercase letters only.\n- At most `3 * 10^4` calls in total.",
        hints=["A trie node can hold both an `is registered` flag and a counter of registered tags in its subtree.", "`unregister` just clears the flag and decrements the counters along the path; there is no need to delete nodes."],
        editorial="Trie where each node has `end` (a tag stops here) and `sub` (registered tags in the subtree). register/unregister first check `end` along the path, then adjust `sub` on every node of the path. countUnder returns the `sub` of the prefix node. hasAncestor walks the tag and checks `end` on every node except the last. All O(length).",
        signature=cls("TagRegistry", [], [("register", [("tag", "string")], "boolean"), ("unregister", [("tag", "string")], "boolean"), ("countUnder", [("prefix", "string")], "int"), ("hasAncestor", [("tag", "string")], "boolean")]),
        samples=[
            ([["TagRegistry", "register", "register", "register", "countUnder", "hasAncestor", "unregister", "countUnder"], [[], ["news"], ["newsfeed"], ["news"], ["new"], ["newsfeed"], ["news"], ["new"]]],
             "Registering \"news\" again returns false. Two tags start with \"new\"; \"news\" is a proper prefix of \"newsfeed\". After removing \"news\" one tag remains."),
        ],
        hidden=lambda rng: [
            [["TagRegistry", "hasAncestor", "countUnder", "unregister", "register", "hasAncestor", "hasAncestor"], [[], ["a"], ["a"], ["a"], ["a"], ["a"], ["ab"]]],
            _tag_ops(rng, 40, "ab", 4),
            _tag_ops(rng, 500, "abc", 6),
            _tag_ops(rng, 3000, "ab", 10),
            _tag_ops(rng, 30000, "ab", 30),
            _tag_ops(rng, 30000, "abc", 12),
            _tag_ops(rng, 30000, "abcdefghijklmnopqrstuvwxyz", 30),
        ],
        reference='''
class TagRegistry:
    def __init__(self):
        self.root = {}

    def _find(self, s):
        node = self.root
        for c in s:
            node = node.get(c)
            if node is None:
                return None
        return node

    def register(self, tag: str) -> bool:
        node = self._find(tag)
        if node is not None and node.get("$"):
            return False
        node = self.root
        for c in tag:
            node = node.setdefault(c, {})
            node["#"] = node.get("#", 0) + 1
        node["$"] = True
        return True

    def unregister(self, tag: str) -> bool:
        node = self._find(tag)
        if node is None or not node.get("$"):
            return False
        node = self.root
        for c in tag:
            node = node[c]
            node["#"] -= 1
        node["$"] = False
        return True

    def countUnder(self, prefix: str) -> int:
        node = self._find(prefix)
        return 0 if node is None else node.get("#", 0)

    def hasAncestor(self, tag: str) -> bool:
        node = self.root
        for i, c in enumerate(tag):
            node = node.get(c)
            if node is None:
                return False
            if i < len(tag) - 1 and node.get("$"):
                return True
        return False
''',
    ),
    problem(
        slug="xor-pairs-at-least-threshold",
        title="XOR Pairs at Least Threshold",
        difficulty="HARD",
        topics=["tries", "bit-manipulation"],
        tags=["binary-trie", "xor", "counting"],
        statement="""
Given an array `nums` of non-negative integers and a threshold `k`, count the pairs of positions `i < j` for which `nums[i] XOR nums[j] >= k`.

Equal values at different positions are different elements, so they form pairs like any others.
""",
        constraints="- `1 <= nums.length <= 2 * 10^4`\n- `0 <= nums[i] < 2^20`\n- `0 <= k <= 2 * 10^6`",
        hints=["Store the numbers in a binary trie (most significant bit first) together with how many numbers pass through each node.", "To count partners `y` with `x XOR y >= k`, walk the trie bit by bit alongside `k`: where `k` has a 0, the whole opposite branch already beats `k`; where `k` has a 1, you must take the opposite branch. Trying all pairs is too slow."],
        editorial="Process the numbers left to right, querying the trie of earlier numbers, then inserting the current one. For a query x walk the 20 bit levels with k's bits: if k's bit is 0, add the count of the child that makes the xor bit 1 (those all exceed k) and continue into the child that keeps the xor bit 0; if k's bit is 1, only the child making the xor bit 1 can still reach k. If the walk survives all bits, the xor equals k and the node's count is added. If k >= 2^20 no xor can reach it. O(20 n).",
        signature=fn("countXorAtLeast", [("nums", "int[]"), ("k", "int")], "long"),
        samples=[
            ([[1, 2, 3], 3], "Only 1 XOR 2 = 3 reaches the threshold; 1 XOR 3 = 2 and 2 XOR 3 = 1 do not."),
            ([[5, 5, 5], 0], "Every pair qualifies when k = 0: three pairs."),
        ],
        hidden=lambda rng: [
            [[7], 0],
            [[0, 0], 1],
            [ints(rng, 12, 0, 15), 5],
            [ints(rng, 300, 0, 1023), 100],
            [ints(rng, 3000, 0, 1048575), 524288],
            [ints(rng, 20000, 0, 1048575), 700000],
            [ints(rng, 20000, 0, 1048575), 0],
            [ints(rng, 20000, 0, 1048575), 1048575],
            [ints(rng, 20000, 0, 1048575), 2000000],
            [[1048575] * 10000 + [0] * 10000, 1048575],
        ],
        reference='''
class Solution:
    def countXorAtLeast(self, nums: List[int], k: int) -> int:
        B = 20
        if k >= (1 << B):
            return 0
        c0 = [0]
        c1 = [0]
        cnt = [0]
        total = 0
        for x in nums:
            node = 0
            alive = True
            for b in range(B - 1, -1, -1):
                xb = (x >> b) & 1
                kb = (k >> b) & 1
                same = c1[node] if xb else c0[node]
                opp = c0[node] if xb else c1[node]
                if kb == 0:
                    if opp:
                        total += cnt[opp]
                    node = same
                else:
                    node = opp
                if not node:
                    alive = False
                    break
            if alive:
                total += cnt[node]
            node = 0
            for b in range(B - 1, -1, -1):
                xb = (x >> b) & 1
                arr = c1 if xb else c0
                if not arr[node]:
                    c0.append(0)
                    c1.append(0)
                    cnt.append(0)
                    arr[node] = len(cnt) - 1
                node = arr[node]
                cnt[node] += 1
        return total
''',
    ),
]
