"""
NeetCode 150: Trees and Tries.

Statements are original CodeForge writing; the problems themselves are the
well-known tasks listed in the NeetCode 150 (metadata: content/vendor, MIT).
"""
from cf import problem, fn, cls, ints, distinct, random_tree, bst, chain_tree, tree_to_wire, word, grid

INT_MIN, INT_MAX = -2**31, 2**31 - 1


# ---------------------------------------------------------------------------
# Tree helpers (dict nodes {"v", "l", "r"}, the same shape cf.tree_to_wire uses)
# ---------------------------------------------------------------------------
def _n(v):
    return {"v": v, "l": None, "r": None}


def _rand_nodes(rng, vals):
    """Random-shaped tree with the given values (in BFS-insertion order); returns the root dict."""
    if not vals:
        return None
    nodes = [_n(vals[0])]
    for v in vals[1:]:
        while True:
            p = rng.choice(nodes)
            side = rng.choice("lr")
            if p[side] is None:
                c = _n(v)
                p[side] = c
                nodes.append(c)
                break
    return nodes[0]


def _chain_nodes(vals, side="r"):
    root = cur = None
    for v in vals:
        x = _n(v)
        if root is None:
            root = x
        else:
            cur[side] = x
        cur = x
    return root


def _zigzag_nodes(vals):
    root = cur = None
    for i, v in enumerate(vals):
        x = _n(v)
        if root is None:
            root = x
        else:
            cur["l" if i % 2 else "r"] = x
        cur = x
    return root


def _balanced_nodes(vals):
    """Height-balanced tree whose in-order traversal is vals."""
    if not vals:
        return None
    mid = len(vals) // 2
    x = _n(vals[mid])
    x["l"] = _balanced_nodes(vals[:mid])
    x["r"] = _balanced_nodes(vals[mid + 1:])
    return x


def _bst_nodes(values):
    root = None
    for v in values:
        node = _n(v)
        if root is None:
            root = node
            continue
        cur = root
        while True:
            side = "l" if v < cur["v"] else "r"
            if cur[side] is None:
                cur[side] = node
                break
            cur = cur[side]
    return root


def _all_nodes(root):
    out, st = [], [root] if root else []
    while st:
        x = st.pop()
        out.append(x)
        for c in (x["r"], x["l"]):
            if c:
                st.append(c)
    return out


def _copy(root):
    if root is None:
        return None
    new_root = _n(root["v"])
    st = [(root, new_root)]
    while st:
        a, b = st.pop()
        for s in "lr":
            if a[s]:
                b[s] = _n(a[s]["v"])
                st.append((a[s], b[s]))
    return new_root


def _preorder(root):
    out, st = [], [root] if root else []
    while st:
        x = st.pop()
        out.append(x["v"])
        if x["r"]:
            st.append(x["r"])
        if x["l"]:
            st.append(x["l"])
    return out


def _inorder(root):
    out, st, cur = [], [], root
    while st or cur:
        while cur:
            st.append(cur)
            cur = cur["l"]
        cur = st.pop()
        out.append(cur["v"])
        cur = cur["r"]
    return out


W = tree_to_wire


# ---------------------------------------------------------------------------
# Generic tree test sets
# ---------------------------------------------------------------------------
def _shape_cases(rng, lo, hi, nmax, chain=5000):
    """Edge cases + large inputs for single-tree problems."""
    return [
        [[]],
        [[rng.randint(lo, hi)]],
        [random_tree(rng, 7, lo, hi)],
        [random_tree(rng, 100, lo, hi)],
        [chain_tree(ints(rng, chain, lo, hi), "l")],
        [chain_tree(ints(rng, chain, lo, hi), "r")],
        [W(_zigzag_nodes(ints(rng, chain, lo, hi)))],
        [W(_balanced_nodes(ints(rng, min(nmax, 4095), lo, hi)))],
        [random_tree(rng, nmax, lo, hi)],
        [random_tree(rng, nmax, lo, lo)],
    ]


def _balanced_cases(rng):
    cases = [[[]], [[1]], [[1, 2]], [[1, 2, None, 3]], [random_tree(rng, 30, -10**4, 10**4)]]
    # perfect-ish balanced tree: true
    cases.append([W(_balanced_nodes(ints(rng, 4095, -10**4, 10**4)))])
    # balanced tree with a 2-node chain hung below its deepest leftmost leaf: false, discovered deep
    t = _balanced_nodes(ints(rng, 4095, -10**4, 10**4))
    cur = t
    while cur["l"]:
        cur = cur["l"]
    cur["l"] = _n(1)
    cur["l"]["l"] = _n(2)
    cases.append([W(t)])
    # same but only one extra node: still balanced
    t = _balanced_nodes(ints(rng, 4000, -10**4, 10**4))
    cur = t
    while cur["r"]:
        cur = cur["r"]
    cur["r"] = _n(7)
    cases.append([W(t)])
    # root's two subtrees have equal height but a subtree deep inside is lopsided: false
    left = _chain_nodes(ints(rng, 20, -10**4, 10**4), "l")
    right = _chain_nodes(ints(rng, 20, -10**4, 10**4), "r")
    root = _n(0)
    root["l"], root["r"] = left, right
    cases.append([W(root)])
    cases.append([chain_tree(ints(rng, 5000, -10**4, 10**4))])
    cases.append([random_tree(rng, 5000, -10**4, 10**4)])
    return cases


def _same_tree_cases(rng):
    cases = [[[], []], [[1], []], [[], [1]], [[4, 4], [4, None, 4]]]
    t = _rand_nodes(rng, ints(rng, 10000, -10**4, 10**4))
    cases.append([W(t), W(t)])
    # one value changed deep inside
    t2 = _copy(t)
    nodes = _all_nodes(t2)
    leaf = rng.choice([x for x in nodes if not x["l"] and not x["r"]])
    leaf["v"] += 1
    cases.append([W(t), W(t2)])
    # an extra leaf somewhere
    t3 = _copy(t)
    for x in _all_nodes(t3)[::-1]:
        if x["l"] is None:
            x["l"] = _n(0)
            break
    cases.append([W(t), W(t3)])
    c = ints(rng, 5000, -10**4, 10**4)
    cases.append([chain_tree(c, "l"), chain_tree(c, "l")])
    cases.append([chain_tree(c, "l"), chain_tree(c, "r")])
    eq = [3] * 5000
    cases.append([chain_tree(eq), chain_tree(eq[:-1])])
    return cases


def _subtree_cases(rng):
    cases = []
    # equal values everywhere: the naive check does a lot of work
    big = _rand_nodes(rng, [1] * 2000)
    sub = _rand_nodes(rng, [1] * 15)
    cases.append([W(big), W(sub)])
    # a real subtree of a large random tree
    t = _rand_nodes(rng, ints(rng, 2000, -10**4, 10**4))
    nodes = _all_nodes(t)
    target = rng.choice([x for x in nodes if 30 <= len(_all_nodes(x)) <= 1000] or nodes)
    cases.append([W(t), W(target)])
    # near miss: same subtree but with one extra leaf at the bottom
    near = _copy(target)
    for x in _all_nodes(near)[::-1]:
        if x["r"] is None:
            x["r"] = _n(10**4)
            break
    cases.append([W(t), W(near)])
    # near miss: subRoot matches the top of a subtree but the tree has more below it
    trimmed = _copy(target)
    for x in _all_nodes(trimmed):
        for s in "lr":
            if x[s] and not x[s]["l"] and not x[s]["r"]:
                x[s] = None
                break
        else:
            continue
        break
    cases.append([W(t), W(trimmed)])
    # long chains of equal values: subRoot is the bottom part / not present
    cases.append([chain_tree([5] * 2000, "l"), chain_tree([5] * 1000, "l")])
    cases.append([chain_tree([5] * 2000, "l"), chain_tree([5] * 999 + [6], "l")])
    cases.append([chain_tree([5] * 2000, "l"), chain_tree([5] * 1000, "r")])
    cases.append([[1], [1]])
    cases.append([[1, 2], [2]])
    cases.append([[2, 2, None, 2], [2, 2]])
    return cases


def _right_view_cases(rng):
    cases = _shape_cases(rng, -100, 100, 10000)[1:]
    # long left arm, short right arm: the view switches sides
    root = _n(0)
    root["l"] = _chain_nodes(list(range(1, 3001)), "l")
    root["r"] = _chain_nodes(list(range(-1, -11, -1)), "r")
    cases.append([W(root)])
    return [[[]]] + cases


def _good_nodes_cases(rng):
    return [
        [[5]],
        [[-10**4, 10**4, -10**4]],
        [random_tree(rng, 50, -10, 10)],
        [chain_tree(list(range(5000)), "l")],
        [chain_tree(list(range(5000, 0, -1)), "r")],
        [W(_zigzag_nodes(ints(rng, 5000, -10**4, 10**4)))],
        [random_tree(rng, 10**5, -10**4, 10**4)],
        [random_tree(rng, 10**5, 7, 7)],
        [W(_balanced_nodes(ints(rng, 65535, -10**4, 10**4)))],
    ]


def _bst_violation(rng, root, equal):
    """Changes a leaf so that it is consistent with its parent but violates a higher ancestor."""
    cands = []
    st = [(root, None, None, None)]  # node, lo, hi, parent side
    while st:
        x, lo, hi, side = st.pop()
        if not x["l"] and not x["r"]:
            if side == "r" and hi is not None:
                cands.append((x, hi, +1))
            if side == "l" and lo is not None:
                cands.append((x, lo, -1))
        if x["l"]:
            st.append((x["l"], lo, x["v"], "l"))
        if x["r"]:
            st.append((x["r"], x["v"], hi, "r"))
    # prefer the deepest-looking candidates (last found by DFS is fine; pick randomly among many)
    x, bound, sgn = rng.choice(cands)
    x["v"] = bound if equal else bound + sgn
    return root


def _validate_cases(rng):
    cases = [
        [[INT_MAX]],
        [[INT_MIN, None, INT_MAX]],
        [[INT_MAX, INT_MAX]],
        [[5, None, 5]],
    ]
    vals = distinct(rng, 10000, -10**9, 10**9) + [INT_MIN, INT_MAX]
    rng.shuffle(vals)
    cases.append([W(_bst_nodes(vals))])
    cases.append([W(_bst_violation(rng, _bst_nodes(vals), equal=True))])
    cases.append([W(_bst_violation(rng, _bst_nodes(vals), equal=False))])
    cases.append([W(_balanced_nodes(sorted(distinct(rng, 8191, -10**9, 10**9) + [INT_MIN, INT_MAX])))])
    # deep chains: increasing right chain is valid; zigzag that narrows correctly is valid
    cases.append([chain_tree(list(range(INT_MAX - 4999, INT_MAX + 1)), "r")])
    bad = list(range(INT_MIN + 4999, INT_MIN - 1, -1))
    bad[-1] = bad[-2]  # equal value at the very bottom
    cases.append([chain_tree(bad, "l")])
    # zigzag inward: lo/hi narrow each step; last node escapes the window by one
    lo, hi, zz = INT_MIN, INT_MAX, []
    for i in range(4000):
        if i % 2 == 0:
            zz.append(hi)
            hi -= 1
        else:
            zz.append(lo)
            lo += 1
    root = _zigzag_nodes(zz)
    cases.append([W(root)])
    root = _zigzag_nodes(zz)
    cur = root
    while cur["l"] or cur["r"]:
        cur = cur["l"] or cur["r"]
    # the last node is a left child (fine against its parent) but equals the lower bound set two levels up
    cur["v"] = zz[-3]
    cases.append([W(root)])
    return cases


def _kth_cases(rng):
    cases = [[[1], 1], [[2, 1, 3], 3], [[2, 1, 3], 1]]
    for n in [50, 1000, 10000]:
        vals = distinct(rng, n, 0, 10**4)
        t = bst(rng, vals)
        cases.append([t, rng.randint(1, n)])
    vals = distinct(rng, 10000, 0, 10**4)
    t = bst(rng, vals)
    cases.append([t, 10000])
    cases.append([chain_tree(list(range(5000)), "r"), 5000])
    cases.append([chain_tree(list(range(5000, 0, -1)), "l"), 1])
    cases.append([chain_tree(list(range(5000, 0, -1)), "l"), 4999])
    cases.append([W(_balanced_nodes(list(range(0, 10**4)))), 6000])
    return cases


def _construct_cases(rng):
    cases = []

    def add(root):
        cases.append([_preorder(root), _inorder(root)])

    add(_n(-1))
    add(_rand_nodes(rng, distinct(rng, 8, -3000, 3000)))
    add(_chain_nodes(distinct(rng, 3000, -3000, 3000), "l"))
    add(_chain_nodes(distinct(rng, 3000, -3000, 3000), "r"))
    add(_zigzag_nodes(distinct(rng, 3000, -3000, 3000)))
    add(_balanced_nodes(distinct(rng, 3000, -3000, 3000)))
    add(_rand_nodes(rng, distinct(rng, 3000, -3000, 3000)))
    add(_rand_nodes(rng, distinct(rng, 500, -3000, 3000)))
    return cases


def _max_path_cases(rng):
    return [
        [[-3]],
        [[-5, -2, -8]],
        [[1, -1000, -1000]],
        [random_tree(rng, 20, -1000, -1)],
        [random_tree(rng, 200, -1000, 1000)],
        [chain_tree(ints(rng, 5000, -1000, 1000), "l")],
        [chain_tree([1000] * 5000, "r")],
        [W(_zigzag_nodes(ints(rng, 5000, -10, 1000)))],
        [random_tree(rng, 30000, -1000, 1000)],
        [random_tree(rng, 30000, -1000, 0)],
        [W(_balanced_nodes(ints(rng, 30000, -1000, 1000)))],
    ]


# ---------------------------------------------------------------------------
# Tries
# ---------------------------------------------------------------------------
def _trie_ops(rng, n, alphabet, maxlen):
    ops, args, words = ["Trie"], [[]], []
    for _ in range(n):
        op = rng.choice(["insert", "insert", "search", "startsWith"])
        if op != "insert" and words and rng.random() < 0.5:
            w = rng.choice(words)
            if op == "startsWith" or rng.random() < 0.4:
                w = w[: rng.randint(1, len(w))]
        else:
            w = word(rng, rng.randint(1, maxlen), alphabet)
        if op == "insert":
            words.append(w)
        ops.append(op)
        args.append([w])
    return [ops, args]


def _wd_ops(rng, n, alphabet, maxlen):
    ops, args, words = ["WordDictionary"], [[]], []
    for _ in range(n):
        op = rng.choice(["addWord", "search", "search"])
        if op == "search" and words and rng.random() < 0.6:
            w = list(rng.choice(words))
        else:
            w = list(word(rng, rng.randint(1, maxlen), alphabet))
        if op == "search":
            for _ in range(rng.randint(0, min(2, len(w)))):
                w[rng.randrange(len(w))] = "."
            if rng.random() < 0.1:
                w = w[:-1] if len(w) > 1 else w + ["a"]
        else:
            words.append("".join(w))
        ops.append(op)
        args.append(["".join(w)])
    return [ops, args]


def _word_search_cases(rng):
    cases = [
        [[["a"]], ["a", "b", "aa"]],
        [[["a", "b"], ["c", "d"]], ["abdc", "acdb", "abcd", "ad", "dbac"]],
        [[["a", "a"], ["a", "a"]], ["aaaa", "aaaaa", "aa"]],
    ]

    def words_from_board(board, k, maxlen):
        m, n = len(board), len(board[0])
        out = set()
        while len(out) < k:
            i, j = rng.randrange(m), rng.randrange(n)
            seen, w = {(i, j)}, board[i][j]
            for _ in range(rng.randint(0, maxlen - 1)):
                nb = [(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= i + a < m and 0 <= j + b < n and (i + a, j + b) not in seen]
                if not nb:
                    break
                i, j = rng.choice(nb)
                seen.add((i, j))
                w += board[i][j]
            out.add(w)
        return out

    for alpha, nwords in [("abcdefghijklmnopqrstuvwxyz", 3000), ("abcd", 30000), ("abc", 30000), ("ab", 1500)]:
        board = grid(rng, 12, 12, alpha)
        ws = words_from_board(board, nwords // 3, 10)
        while len(ws) < nwords:
            ws.add(word(rng, rng.randint(1, 10), alpha))
        ws = sorted(ws)
        rng.shuffle(ws)
        cases.append([board, ws])
    # mostly one letter: many partial matches must be pruned
    board = [["a"] * 12 for _ in range(12)]
    board[rng.randrange(12)][rng.randrange(12)] = "b"
    ws = sorted({"a" * k for k in range(1, 11)} | {"a" * k + "b" for k in range(0, 10)} | {"b" + "a" * k for k in range(0, 10)}
                | {"a" * k + "c" for k in range(1, 10)})
    cases.append([board, ws])
    cases.append([grid(rng, 1, 12, "xyz"), sorted({word(rng, rng.randint(1, 10), "xyz") for _ in range(2000)})])
    cases.append([grid(rng, 12, 1, "xyz"), sorted({word(rng, rng.randint(1, 10), "xyz") for _ in range(2000)})])
    return cases


PROBLEMS = [
    problem(
        slug="invert-binary-tree",
        title="Invert Binary Tree",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "dfs", "bfs"],
        statement="""
Turn a binary tree into its mirror image: at every node, the left and right subtrees trade places.

Given the `root` of the tree, perform the mirroring and return the root of the result.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-100 <= Node.val <= 100`\n- Tree depth `<= 5000`",
        hints=["Mirroring a tree means mirroring both children and then swapping them.", "An explicit stack or queue avoids deep recursion on tall trees."],
        editorial="Visit every node (DFS or BFS) and swap its `left` and `right` pointers. The order of visits does not matter because each swap is local. O(n) time, O(h) or O(width) extra space.",
        signature=fn("invertTree", [("root", "TreeNode")], "TreeNode"),
        samples=[([[8, 3, 10, 1, 6]], "3 and 10 swap, then 1 and 6 swap under 3."), ([[2, None, 5]], "A lone right child becomes a left child.")],
        hidden=lambda rng: _shape_cases(rng, -100, 100, 10000),
        reference='''
class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        stack = [root]
        while stack:
            node = stack.pop()
            if node:
                node.left, node.right = node.right, node.left
                stack.append(node.left)
                stack.append(node.right)
        return root
''',
    ),
    problem(
        slug="maximum-depth-of-binary-tree",
        title="Maximum Depth of Binary Tree",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "dfs", "bfs"],
        statement="""
The depth of a binary tree is the number of nodes on its longest path from the root down to a leaf.

Given `root`, return the tree's depth. An empty tree has depth `0`.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-100 <= Node.val <= 100`\n- Tree depth `<= 5000`",
        hints=["The depth of a node is one more than the larger depth of its two children.", "Alternatively, count the levels of a breadth-first traversal."],
        editorial="Recursively, `depth(node) = 1 + max(depth(left), depth(right))` with `depth(null) = 0`. Iteratively, a level-by-level BFS counts the levels. O(n) time.",
        signature=fn("maxDepth", [("root", "TreeNode")], "int"),
        samples=[([[4, 7, 2, None, None, 9, 1, 3]], "The path 4 → 2 → 9 → 3 has four nodes."), ([[]], "An empty tree has depth 0.")],
        hidden=lambda rng: _shape_cases(rng, -100, 100, 10000),
        reference='''
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        depth, level = 0, [root] if root else []
        while level:
            depth += 1
            level = [c for n in level for c in (n.left, n.right) if c]
        return depth
''',
    ),
    problem(
        slug="diameter-of-binary-tree",
        title="Diameter of Binary Tree",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "dfs"],
        statement="""
Measure the longest path between any two nodes of a binary tree, counting **edges**. The path may or may not pass through the root, and it never visits a node twice.

Given `root`, return that length.
""",
        constraints="- `1 <=` number of nodes `<= 10^4`\n- `-100 <= Node.val <= 100`\n- Tree depth `<= 5000`",
        hints=["Every path has a single highest node. Through that node, the path goes down into its left subtree and its right subtree.", "Compute heights bottom-up and track the best `leftHeight + rightHeight` seen."],
        editorial="A post-order traversal returns each subtree's height; at each node the longest path through it is `height(left) + height(right)` edges. Keep the maximum. O(n) time.",
        signature=fn("diameterOfBinaryTree", [("root", "TreeNode")], "int"),
        samples=[([[1, 2, 3, 4, 5]], "4 → 2 → 1 → 3 has three edges."), ([[1, 2, None, 3, 4, 5, None, None, 6]], "The longest path, 5 → 3 → 2 → 4 → 6, avoids the root.")],
        hidden=lambda rng: _shape_cases(rng, -100, 100, 10000)[1:],
        reference='''
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best, height, stack = 0, {None: 0}, [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                l, r = height[node.left], height[node.right]
                best = max(best, l + r)
                height[node] = 1 + max(l, r)
            else:
                stack.append((node, True))
                stack.append((node.left, False))
                stack.append((node.right, False))
        return best
''',
    ),
    problem(
        slug="balanced-binary-tree",
        title="Balanced Binary Tree",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "dfs"],
        statement="""
Call a binary tree *height-balanced* when, for **every** node, the heights of its left and right subtrees differ by no more than one.

Given `root`, return `true` if the tree is height-balanced and `false` otherwise. The empty tree is balanced.
""",
        constraints="- `0 <=` number of nodes `<= 5000`\n- `-10^4 <= Node.val <= 10^4`",
        hints=["Checking only the root is not enough — the condition must hold at every node.", "Return the height bottom-up, and a sentinel (such as -1) as soon as some subtree is unbalanced."],
        editorial="Post-order: compute the heights of both children; if either is unbalanced or they differ by more than 1, report unbalanced, otherwise return `1 + max`. Each node is visited once: O(n).",
        signature=fn("isBalanced", [("root", "TreeNode")], "boolean"),
        samples=[([[1, 2, 3, None, None, 4]], "Every node's subtrees differ in height by at most one."), ([[1, 2, None, 3]], "The root has a left subtree of height 2 and no right subtree.")],
        hidden=_balanced_cases,
        reference='''
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        height, stack = {None: 0}, [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                l, r = height[node.left], height[node.right]
                if abs(l - r) > 1:
                    return False
                height[node] = 1 + max(l, r)
            else:
                stack.append((node, True))
                stack.append((node.left, False))
                stack.append((node.right, False))
        return True
''',
    ),
    problem(
        slug="same-tree",
        title="Same Tree",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "dfs"],
        statement="""
Two binary trees are identical when they have exactly the same shape and every pair of corresponding nodes holds the same value.

Given the roots `p` and `q`, return `true` if the two trees are identical.
""",
        constraints="- `0 <=` number of nodes in each tree `<= 10^4`\n- `-10^4 <= Node.val <= 10^4`\n- Tree depth `<= 5000`",
        hints=["Compare the roots, then compare the left subtrees and the right subtrees in the same way."],
        editorial="Walk both trees in lockstep (recursively or with a stack of node pairs). A pair matches when both are null, or both exist with equal values and their children match. O(min(n, m)).",
        signature=fn("isSameTree", [("p", "TreeNode"), ("q", "TreeNode")], "boolean"),
        samples=[([[3, 1, 6], [3, 1, 6]], "Same shape, same values."), ([[3, 1], [3, None, 1]], "The 1 hangs on different sides.")],
        hidden=_same_tree_cases,
        reference='''
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        stack = [(p, q)]
        while stack:
            a, b = stack.pop()
            if a is None and b is None:
                continue
            if a is None or b is None or a.val != b.val:
                return False
            stack.append((a.left, b.left))
            stack.append((a.right, b.right))
        return True
''',
    ),
    problem(
        slug="subtree-of-another-tree",
        title="Subtree of Another Tree",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "dfs", "string-matching"],
        statement="""
A *subtree* of a binary tree consists of some node together with **all** of its descendants (the whole tree counts as a subtree of itself).

Given two non-empty trees `root` and `subRoot`, return `true` if some subtree of `root` is identical to `subRoot` in both shape and values.
""",
        constraints="- `1 <=` number of nodes in `root` `<= 2000`\n- `1 <=` number of nodes in `subRoot` `<= 1000`\n- `-10^4 <= Node.val <= 10^4`",
        hints=["For every node of `root`, ask whether the tree starting there equals `subRoot`.", "For a faster check, serialize both trees with null markers and look for one string inside the other."],
        editorial="The direct approach tries each node of `root` as a starting point and runs a same-tree comparison: O(n·m), fine for these limits. Serializing both trees (with explicit null markers and value delimiters) and running a substring search such as KMP brings it to O(n + m).",
        signature=fn("isSubtree", [("root", "TreeNode"), ("subRoot", "TreeNode")], "boolean"),
        samples=[([[7, 3, 9, 2, 5], [3, 2, 5]], "The subtree under 3 matches."), ([[7, 3, 9, 2, 5, None, None, 1], [3, 2, 5]], "Under 3 there is an extra node 1, so no subtree matches exactly.")],
        hidden=_subtree_cases,
        reference='''
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def ser(node):
            out, stack = [], [node]
            while stack:
                n = stack.pop()
                if n is None:
                    out.append("#")
                else:
                    out.append(str(n.val))
                    stack.append(n.right)
                    stack.append(n.left)
            return "," + ",".join(out) + ","
        return ser(subRoot) in ser(root)
''',
    ),
    problem(
        slug="binary-tree-level-order-traversal",
        title="Binary Tree Level Order Traversal",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "bfs"],
        statement="""
Read a binary tree one level at a time, from the root level downward, and within each level from left to right.

Given `root`, return a list with one inner list per level holding that level's values in left-to-right order. An empty tree gives an empty list.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-1000 <= Node.val <= 1000`\n- Tree depth `<= 5000`",
        hints=["A queue processes nodes in exactly the order needed.", "Before processing a level, note how many nodes are currently in the queue."],
        editorial="Breadth-first search: repeatedly take all nodes of the current level, record their values, and enqueue their children (left before right) to form the next level. O(n).",
        signature=fn("levelOrder", [("root", "TreeNode")], "list<list<int>>"),
        samples=[([[5, 1, 8, None, 4, 6]], "Levels: [5], [1, 8], [4, 6]."), ([[]], "No levels at all.")],
        hidden=lambda rng: _shape_cases(rng, -1000, 1000, 10000),
        reference='''
class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        res, level = [], [root] if root else []
        while level:
            res.append([n.val for n in level])
            level = [c for n in level for c in (n.left, n.right) if c]
        return res
''',
    ),
    problem(
        slug="binary-tree-right-side-view",
        title="Binary Tree Right Side View",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "bfs", "dfs"],
        statement="""
Picture yourself standing to the right of a binary tree and looking at it. On each level you can only see the node that is furthest to the right.

Given `root`, return the values you can see, ordered from the top level to the bottom level.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-100 <= Node.val <= 100`\n- Tree depth `<= 5000`",
        hints=["The visible node of a level is the last one a left-to-right level traversal reaches.", "A node on the left can be visible when the right side of the tree is shorter."],
        editorial="Do a BFS level by level and record the last node of each level; or do a DFS that visits right children first and records the first node seen at each new depth. O(n).",
        signature=fn("rightSideView", [("root", "TreeNode")], "list<int>"),
        samples=[([[1, 2, 3, None, 5, None, 4]], "From the right you see 1, 3 and 4."), ([[1, 2, 3, 4]], "The bottom level only has 4, on the left side.")],
        hidden=_right_view_cases,
        reference='''
class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        res, level = [], [root] if root else []
        while level:
            res.append(level[-1].val)
            level = [c for n in level for c in (n.left, n.right) if c]
        return res
''',
    ),
    problem(
        slug="count-good-nodes-in-binary-tree",
        title="Count Good Nodes in Binary Tree",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "dfs"],
        statement="""
In a binary tree, a node is *good* if no node on the path from the root down to it (the node itself included) has a strictly larger value.

Given `root`, return how many nodes are good. The root is always good.
""",
        constraints="- `1 <=` number of nodes `<= 10^5`\n- `-10^4 <= Node.val <= 10^4`\n- Tree depth `<= 5000`",
        hints=["While walking down, carry the largest value seen so far on the current path."],
        editorial="DFS from the root passing `maxSoFar`. A node is good when `node.val >= maxSoFar`; its children receive `max(maxSoFar, node.val)`. O(n) time, O(h) space.",
        signature=fn("goodNodes", [("root", "TreeNode")], "int"),
        samples=[([[2, 1, 4, 3, None, 2, 5]], "The good nodes are 2, 4, 3 and 5. The node 1 is below 2, and the lower 2 is below 4."), ([[-1, -1, -2]], "The left -1 ties the root, so it is good; -2 is not.")],
        hidden=_good_nodes_cases,
        reference='''
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        count, stack = 0, [(root, root.val)]
        while stack:
            node, best = stack.pop()
            if node.val >= best:
                count += 1
                best = node.val
            if node.left:
                stack.append((node.left, best))
            if node.right:
                stack.append((node.right, best))
        return count
''',
    ),
    problem(
        slug="validate-binary-search-tree",
        title="Validate Binary Search Tree",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "binary-search-tree", "dfs"],
        statement="""
Decide whether a binary tree is a **valid binary search tree**. That requires, for every node:

- every value in its left subtree is strictly smaller than the node's value;
- every value in its right subtree is strictly larger than the node's value.

Equal values are therefore never allowed. Given `root`, return `true` if the tree is a valid BST.
""",
        constraints="- `1 <=` number of nodes `<= 10^4`\n- `-2^31 <= Node.val <= 2^31 - 1`\n- Tree depth `<= 5000`",
        hints=["Comparing a node only with its direct children is not enough: a node deep in the left subtree must still be smaller than the root.", "Pass down an allowed open interval (low, high), or check that an in-order traversal is strictly increasing.", "Values reach the 32-bit limits, so do not use those limits themselves as \"no bound\" sentinels."],
        editorial="DFS carrying the open interval each node must lie in: the left child narrows the upper bound to the parent's value, the right child narrows the lower bound. Use null/infinite bounds rather than `INT_MIN`/`INT_MAX`, because those values may appear in the tree. An in-order traversal that checks strict increase works too. O(n).",
        signature=fn("isValidBST", [("root", "TreeNode")], "boolean"),
        samples=[([[6, 4, 9, 2, 5]], "Every node respects the bounds set by all of its ancestors."), ([[6, 4, 9, 2, 7]], "7 is a right child of 4 (fine locally) but it sits in the left subtree of 6.")],
        hidden=_validate_cases,
        reference='''
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack, prev, cur = [], None, root
        while stack or cur:
            while cur:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            if prev is not None and cur.val <= prev:
                return False
            prev = cur.val
            cur = cur.right
        return True
''',
    ),
    problem(
        slug="kth-smallest-element-in-a-bst",
        title="Kth Smallest Element in a BST",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "binary-search-tree", "dfs"],
        statement="""
Given the `root` of a binary search tree and an integer `k`, return the `k`-th smallest value stored in the tree, where `k = 1` means the minimum.
""",
        constraints="- `1 <= k <= n <= 10^4` where `n` is the number of nodes\n- `0 <= Node.val <= 10^4`\n- All values are distinct.\n- Tree depth `<= 5000`",
        hints=["An in-order traversal of a BST lists its values in increasing order.", "You can stop the traversal as soon as the k-th value has been produced."],
        editorial="Iterative in-order traversal with a stack, counting visited nodes and returning when the count reaches `k`. O(h + k) time. (If the tree were modified often, storing subtree sizes in each node would give O(h) queries.)",
        signature=fn("kthSmallest", [("root", "TreeNode"), ("k", "int")], "int"),
        samples=[([[5, 2, 8, 1, 3], 2], "In order the values are 1, 2, 3, 5, 8; the second is 2."), ([[5, 2, 8, 1, 3], 5], "The largest value is 8.")],
        hidden=_kth_cases,
        reference='''
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack, cur = [], root
        while True:
            while cur:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            k -= 1
            if k == 0:
                return cur.val
            cur = cur.right
''',
    ),
    problem(
        slug="construct-binary-tree-from-preorder-and-inorder-traversal",
        title="Construct Binary Tree from Preorder and Inorder Traversal",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "divide-and-conquer", "hash-map"],
        statement="""
A binary tree with **distinct** values was traversed twice: `preorder` lists its values in pre-order (node, left subtree, right subtree) and `inorder` lists them in in-order (left subtree, node, right subtree).

Rebuild the tree and return its root.
""",
        constraints="- `1 <= preorder.length <= 3000`\n- `inorder.length == preorder.length`\n- `-3000 <= value <= 3000`, all values distinct\n- Both arrays come from the same binary tree.",
        hints=["The first value of `preorder` is the root.", "Its position in `inorder` tells you how many values belong to the left subtree.", "A hash map from value to in-order index avoids repeated linear searches."],
        editorial="Take roots from `preorder` left to right. For each root, its in-order index splits the current in-order range into the left and right subtrees; build the left subtree first, then the right. With a value→index map every node costs O(1), so the whole build is O(n). Trees up to 3000 nodes deep may need an iterative version or a raised recursion limit.",
        signature=fn("buildTree", [("preorder", "int[]"), ("inorder", "int[]")], "TreeNode"),
        samples=[([[5, 3, 1, 4, 8, 9], [1, 3, 4, 5, 8, 9]], "5 is the root; 1, 3, 4 form its left subtree and 8, 9 its right."), ([[7], [7]], "A single node.")],
        hidden=_construct_cases,
        reference='''
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        root = TreeNode(preorder[0])
        stack, j = [root], 0
        for v in preorder[1:]:
            node, parent = TreeNode(v), None
            while stack and stack[-1].val == inorder[j]:
                parent = stack.pop()
                j += 1
            if parent:
                parent.right = node
            else:
                stack[-1].left = node
            stack.append(node)
        return root
''',
    ),
    problem(
        slug="binary-tree-maximum-path-sum",
        title="Binary Tree Maximum Path Sum",
        difficulty="HARD",
        topics=["trees"],
        tags=["tree", "dfs", "dynamic-programming"],
        statement="""
A *path* in a binary tree is a sequence of at least one node where each consecutive pair is joined by an edge and no node appears twice. A path does not have to include the root, and it can go up and then back down through one turning node.

Given `root`, return the largest possible sum of the node values along any path.
""",
        constraints="- `1 <=` number of nodes `<= 3 * 10^4`\n- `-1000 <= Node.val <= 1000`\n- Tree depth `<= 5000`",
        hints=["Every path has one highest node where it may turn.", "For each node compute the best downward path starting at it; a negative contribution from a child is better dropped (use 0).", "The best path turning at a node is `node.val + gainLeft + gainRight`."],
        editorial="Post-order DFS returning `gain(node) = node.val + max(0, gain(left), gain(right))`. At each node update the answer with `node.val + max(0, gain(left)) + max(0, gain(right))`. Remember a path has at least one node, so an all-negative tree yields its largest single value. O(n).",
        signature=fn("maxPathSum", [("root", "TreeNode")], "int"),
        samples=[([[2, -1, 3]], "The path -1 → 2 → 3 sums to 4, but 2 → 3 alone sums to 5."), ([[-7, 4, 10, None, None, -2, 6]], "10 → 6 gives 16; going through -7 would only lower it.")],
        hidden=_max_path_cases,
        reference='''
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best, gain, stack = root.val, {None: 0}, [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                l, r = max(0, gain[node.left]), max(0, gain[node.right])
                best = max(best, node.val + l + r)
                gain[node] = node.val + max(l, r)
            else:
                stack.append((node, True))
                stack.append((node.left, False))
                stack.append((node.right, False))
        return best
''',
    ),
    problem(
        slug="implement-trie-prefix-tree",
        title="Implement Trie Prefix Tree",
        difficulty="MEDIUM",
        topics=["tries"],
        tags=["trie", "design", "string"],
        statement="""
Build a **trie** (prefix tree): a structure that stores strings so that whole-word lookups and prefix lookups are fast. Implement `Trie`:

- `Trie()` creates an empty trie.
- `insert(word)` stores `word`.
- `search(word)` returns `true` if `word` was inserted before (as a whole word).
- `startsWith(prefix)` returns `true` if at least one inserted word begins with `prefix`.

Tests list the operations and their arguments; the expected output lists each operation's return value (`null` for operations that return nothing).
""",
        constraints="- `1 <= word.length, prefix.length <= 2000`\n- Words and prefixes use lowercase English letters only.\n- At most `3 * 10^4` calls in total.",
        hints=["Each trie node maps a character to a child node and remembers whether a word ends there.", "`search` and `startsWith` walk the same path; they differ only in the final check."],
        editorial="Store a root node whose children are indexed by character, plus an end-of-word flag per node. `insert` walks/creates the path; `search` walks it and checks the flag; `startsWith` only needs the path to exist. Each call costs O(length).",
        signature=cls("Trie", [], [("insert", [("word", "string")], "void"), ("search", [("word", "string")], "boolean"), ("startsWith", [("prefix", "string")], "boolean")]),
        samples=[
            ([["Trie", "insert", "search", "search", "startsWith", "insert", "search"], [[], ["cart"], ["car"], ["cart"], ["car"], ["car"], ["car"]]],
             "\"car\" is only a prefix until it is inserted as a word."),
        ],
        hidden=lambda rng: [
            _trie_ops(rng, 10, "ab", 3),
            _trie_ops(rng, 200, "abc", 5),
            _trie_ops(rng, 2000, "abcdefghijklmnopqrstuvwxyz", 8),
            _trie_ops(rng, 30000, "abc", 10),
            _trie_ops(rng, 30000, "abcdefghijklmnopqrstuvwxyz", 12),
            _trie_ops(rng, 300, "ab", 2000),
            [["Trie", "search", "startsWith", "insert", "search", "startsWith", "search"], [[], ["a"], ["a"], ["a"], ["a"], ["a"], ["aa"]]],
        ],
        reference='''
class Trie:
    def __init__(self):
        self.root = {}

    def insert(self, word: str) -> None:
        node = self.root
        for c in word:
            node = node.setdefault(c, {})
        node["$"] = True

    def _walk(self, s):
        node = self.root
        for c in s:
            node = node.get(c)
            if node is None:
                return None
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and "$" in node

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
''',
    ),
    problem(
        slug="design-add-and-search-words-data-structure",
        title="Design Add and Search Words Data Structure",
        difficulty="MEDIUM",
        topics=["tries"],
        tags=["trie", "design", "dfs", "string"],
        statement="""
Design a dictionary of words that supports pattern lookups. Implement `WordDictionary`:

- `WordDictionary()` creates an empty dictionary.
- `addWord(word)` adds `word`.
- `search(word)` returns `true` if some added word matches `word` exactly, where every `.` in `word` matches any single letter. The match must cover the whole word (same length).

Tests list the operations and their arguments; the expected output lists each operation's return value (`null` for operations that return nothing).
""",
        constraints="- `1 <= word.length <= 25`\n- `addWord` receives lowercase letters only; `search` receives lowercase letters and `.`.\n- A search pattern contains at most 2 dots.\n- At most `10^4` calls in total.",
        hints=["Store the words in a trie.", "On a `.`, try every child of the current node; on a letter, follow only that letter."],
        editorial="Insert words into a trie. Search with DFS over (node, position): a letter follows one edge, a dot branches into all children, and the match succeeds at the end of the pattern only on an end-of-word node. With at most two dots each search costs O(26² · L) in the worst case.",
        signature=cls("WordDictionary", [], [("addWord", [("word", "string")], "void"), ("search", [("word", "string")], "boolean")]),
        samples=[
            ([["WordDictionary", "addWord", "addWord", "search", "search", "search", "search"], [[], ["lamp"], ["lime"], ["l..p"], ["li.e"], ["l.."], ["...."]]],
             "\"l..p\" matches lamp, \"li.e\" matches lime, \"l..\" is too short, and \"....\" matches either."),
        ],
        hidden=lambda rng: [
            _wd_ops(rng, 10, "ab", 3),
            _wd_ops(rng, 300, "abc", 4),
            _wd_ops(rng, 3000, "abcdefghijklmnopqrstuvwxyz", 6),
            _wd_ops(rng, 10000, "abcde", 25),
            _wd_ops(rng, 10000, "ab", 8),
            _wd_ops(rng, 10000, "abcdefghijklmnopqrstuvwxyz", 4),
            [["WordDictionary", "search", "addWord", "search", "search", "search"], [[], ["."], ["z"], ["."], [".."], ["z"]]],
        ],
        reference='''
class WordDictionary:
    def __init__(self):
        self.root = {}

    def addWord(self, word: str) -> None:
        node = self.root
        for c in word:
            node = node.setdefault(c, {})
        node["$"] = True

    def search(self, word: str) -> bool:
        stack, n = [(self.root, 0)], len(word)
        while stack:
            node, i = stack.pop()
            if i == n:
                if "$" in node:
                    return True
                continue
            c = word[i]
            if c == ".":
                for k, child in node.items():
                    if k != "$":
                        stack.append((child, i + 1))
            elif c in node:
                stack.append((node[c], i + 1))
        return False
''',
    ),
    problem(
        slug="word-search-ii",
        title="Word Search II",
        difficulty="HARD",
        topics=["tries", "backtracking"],
        tags=["trie", "backtracking", "matrix"],
        statement="""
You are given an `m x n` grid of lowercase letters `board` and a list of distinct strings `words`.

A word can be *traced* on the board if its letters appear, in order, on a sequence of cells where each cell is horizontally or vertically adjacent to the previous one. A single cell may be used at most once within the same word.

Return every word from `words` that can be traced on the board, in any order.
""",
        constraints="- `1 <= m, n <= 12`\n- `1 <= words.length <= 3 * 10^4`\n- `1 <= words[i].length <= 10`\n- `board` and `words` contain lowercase English letters only.\n- All strings in `words` are distinct.",
        hints=["Searching for each word separately repeats a lot of work.", "Put all words in a trie and run one DFS from each cell, following trie edges as you go.", "Remove words from the trie once found, and prune trie branches that become empty."],
        editorial="Build a trie of the words. From every cell, backtrack over adjacent unused cells while the path spells a trie prefix; when the current trie node ends a word, record it and clear the marker so it is reported once. Deleting exhausted trie nodes keeps later searches from re-exploring dead branches.",
        signature=fn("findWords", [("board", "char[][]"), ("words", "string[]")], "list<string>"),
        checker="ANY_ORDER",
        samples=[
            ([[["c", "a", "t"], ["o", "r", "s"], ["w", "e", "n"]], ["cat", "cow", "ten", "rat", "rose"]], "cat, cow and rat can be traced; ten and rose cannot."),
            ([[["x", "y"]], ["xyx", "yx"]], "yx works, but xyx would reuse the cell holding x."),
        ],
        hidden=_word_search_cases,
        reference='''
class Solution:
    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:
        root = {}
        for w in words:
            node = root
            for c in w:
                node = node.setdefault(c, {})
            node["$"] = w
        m, n, res = len(board), len(board[0]), []

        def dfs(i, j, parent):
            c = board[i][j]
            node = parent[c]
            w = node.pop("$", None)
            if w:
                res.append(w)
            board[i][j] = "#"
            if i > 0 and board[i - 1][j] in node:
                dfs(i - 1, j, node)
            if i + 1 < m and board[i + 1][j] in node:
                dfs(i + 1, j, node)
            if j > 0 and board[i][j - 1] in node:
                dfs(i, j - 1, node)
            if j + 1 < n and board[i][j + 1] in node:
                dfs(i, j + 1, node)
            board[i][j] = c
            if not node:
                parent.pop(c)

        for i in range(m):
            for j in range(n):
                if board[i][j] in root:
                    dfs(i, j, root)
        return res
''',
    ),
]
