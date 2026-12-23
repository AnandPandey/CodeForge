"""
Judged versions of catalog link-out problems (linked lists and trees), written
for CodeForge with original statements and LeetCode-compatible signatures.
"""
from cf import problem, fn, ints, distinct, chain_tree, tree_to_wire


# ---------------------------------------------------------------------------
# Tree helpers (dict nodes {"v","l","r"}); all iterative
# ---------------------------------------------------------------------------
def _rt(rng, n, lo=-100, hi=100, values=None):
    """Random binary tree with n nodes (dict nodes), built constructively."""
    if n == 0:
        return None
    vals = values if values is not None else [rng.randint(lo, hi) for _ in range(n)]
    root = {"v": vals[0], "l": None, "r": None}
    slots = [(root, "l"), (root, "r")]
    for i in range(1, n):
        j = rng.randrange(len(slots))
        slots[j], slots[-1] = slots[-1], slots[j]
        p, side = slots.pop()
        node = {"v": vals[i], "l": None, "r": None}
        p[side] = node
        slots.append((node, "l"))
        slots.append((node, "r"))
    return root


def _zig_chain(vals):
    """Path that alternates left/right child at every step."""
    root = {"v": vals[0], "l": None, "r": None}
    cur = root
    for i, v in enumerate(vals[1:]):
        node = {"v": v, "l": None, "r": None}
        cur["l" if i % 2 == 0 else "r"] = node
        cur = node
    return root


def _wire(root):
    return tree_to_wire(root)


def _nodes(root):
    out, st = [], [root] if root else []
    while st:
        x = st.pop()
        out.append(x)
        for c in (x["l"], x["r"]):
            if c:
                st.append(c)
    return out


def _mirror(root):
    if root is None:
        return None
    new_root = {"v": root["v"], "l": None, "r": None}
    st = [(root, new_root)]
    while st:
        a, b = st.pop()
        if a["l"]:
            b["r"] = {"v": a["l"]["v"], "l": None, "r": None}
            st.append((a["l"], b["r"]))
        if a["r"]:
            b["l"] = {"v": a["r"]["v"], "l": None, "r": None}
            st.append((a["r"], b["l"]))
    return new_root


def _sym_root(t, v=0):
    return {"v": v, "l": t, "r": _mirror(t)}


def _leaf_sums(root):
    sums, st = [], [(root, root["v"])]
    while st:
        x, s = st.pop()
        if not x["l"] and not x["r"]:
            sums.append(s)
        for c in (x["l"], x["r"]):
            if c:
                st.append((c, s + c["v"]))
    return sums


def _inner_sums(root):
    sums, st = [], [(root, root["v"])]
    while st:
        x, s = st.pop()
        if x["l"] or x["r"]:
            sums.append(s)
        for c in (x["l"], x["r"]):
            if c:
                st.append((c, s + c["v"]))
    return sums


# ---------------------------------------------------------------------------
# Linked list cases
# ---------------------------------------------------------------------------
def _middle_cases(rng):
    cases = [[[7]], [[1, 2]], [[1, 2, 3]], [[4, 4, 4, 4]], [[-5, 0, 5, 10, -5, 0]]]
    for n in (9, 100, 99999, 100000):
        cases.append([ints(rng, n, -100, 100)])
    return cases


def _rev2_cases(rng):
    cases = [[[5], 1, 1], [[1, 2], 1, 2], [[1, 2, 3, 4, 5], 2, 4], [[1, 2, 3, 4, 5], 1, 5], [[1, 2, 3, 4, 5], 3, 3], [[1, 2, 3, 4, 5], 4, 5]]
    for n in (12, 1000):
        v = ints(rng, n, -500, 500)
        a = rng.randint(1, n)
        cases.append([v, a, rng.randint(a, n)])
    n = 50000
    v = ints(rng, n, -500, 500)
    cases.append([v, 1, n])
    cases.append([v, 2, n - 1])
    cases.append([v, 20000, 49000])
    return cases


def _rotate_cases(rng):
    cases = [[[], 3], [[9], 100], [[1, 2], 0], [[1, 2, 3, 4, 5], 2], [[1, 2, 3, 4, 5], 5], [[1, 2, 3, 4, 5], 7], [[-1, 0, 1], 2000000000]]
    for n in (10, 1000):
        cases.append([ints(rng, n, -100, 100), rng.randint(0, 3 * n)])
    n = 50000
    cases.append([ints(rng, n, -100, 100), rng.randint(0, 2000000000)])
    cases.append([ints(rng, n, -100, 100), 49999])
    return cases


def _sort_cases(rng):
    cases = [[[]], [[3]], [[2, 1]], [[5, 5, 5, 5]], [[1, 2, 3, 4, 5]], [[5, 4, 3, 2, 1]], [[-1, 5, 3, 4, 0]]]
    cases.append([ints(rng, 200, -100000, 100000)])
    cases.append([ints(rng, 50000, -100000, 100000)])
    cases.append([ints(rng, 50000, -3, 3)])
    cases.append([list(range(50000, 0, -1))])
    return cases


# ---------------------------------------------------------------------------
# Tree cases
# ---------------------------------------------------------------------------
def _symmetric_cases(rng):
    cases = [[[]], [[4]], [[1, 2, 2]], [[1, 2, 3]], [[1, 2, 2, None, 3, None, 3]], [[1, 2, 2, 3, 4, 4, 3]]]
    # symmetric random trees
    for n in (10, 500, 4999):
        cases.append([_wire(_sym_root(_rt(rng, n, -50, 50), 7))])
    # asymmetric: change one value on the right side
    t = _rt(rng, 3000, -50, 50)
    r = _sym_root(t, 1)
    ns = _nodes(r["r"])
    ns[rng.randrange(len(ns))]["v"] += 1
    cases.append([_wire(r)])
    # asymmetric: drop a leaf on the right side
    t = _rt(rng, 3000, -50, 50)
    r = _sym_root(t, 1)
    leaves = [x for x in _nodes(r["r"]) if not x["l"] and not x["r"] and x is not r["r"]]
    victim = leaves[0]
    for x in _nodes(r["r"]):
        if x["l"] is victim:
            x["l"] = None
            break
        if x["r"] is victim:
            x["r"] = None
            break
    cases.append([_wire(r)])
    # deep symmetric chains (depth ~ 5000) and a "same direction" chain that is not symmetric
    vals = ints(rng, 4999, -9, 9)
    cases.append([_wire(_sym_root(_zig_chain(vals), 0))])
    cases.append([_wire({"v": 0, "l": {"v": 1, "l": None, "r": None}, "r": {"v": 1, "l": None, "r": None}})])
    left_chain = chain_tree(ints(rng, 5000, 1, 5), "l")
    # a root with two left-going chains of equal values: not symmetric
    c1 = _rt(rng, 1)
    c1 = {"v": 0, "l": None, "r": None}
    cur = c1
    for _ in range(4999):
        cur["l"] = {"v": 3, "l": None, "r": None}
        cur = cur["l"]
    c2 = {"v": 3, "l": None, "r": None}
    cur = c2
    for _ in range(4998):
        cur["l"] = {"v": 3, "l": None, "r": None}
        cur = cur["l"]
    cases.append([_wire({"v": 3, "l": c1, "r": c2})])
    return cases


def _path_sum_cases(rng):
    cases = [[[], 0], [[5], 5], [[5], 4], [[1, 2], 1], [[1, 2], 3], [[-2, None, -3], -5], [[1, -2, -3, 1, 3, -2, None, -1], -1]]
    for n, lo, hi in ((15, -20, 20), (800, -100, 100), (10000, -1000, 1000)):
        r = _rt(rng, n, lo, hi)
        ls = _leaf_sums(r)
        cases.append([_wire(r), rng.choice(ls)])
        ins = _inner_sums(r)
        bad = [s for s in ins if s not in set(ls)]
        cases.append([_wire(r), bad[0] if bad else max(ls) + 1])
    vals = ints(rng, 10000, -1000, 1000)
    root = chain_tree(vals, "r")
    total = sum(vals)
    cases.append([root, total])
    cases.append([root, total - vals[-1]])
    cases.append([_wire(_zig_chain(vals)), total])
    return cases


def _zigzag_cases(rng):
    cases = [[[]], [[8]], [[1, 2, 3, 4, None, None, 5]], [[3, 9, 20, None, None, 15, 7]], [[1, None, 2, None, 3]]]
    for n in (12, 700, 10000):
        cases.append([_wire(_rt(rng, n, -100, 100))])
    cases.append([chain_tree(ints(rng, 10000, -100, 100), "l")])
    cases.append([_wire(_zig_chain(ints(rng, 10000, -100, 100)))])
    # complete tree of 10000 nodes
    cases.append([ints(rng, 10000, -100, 100)])
    return cases


def _rob_cases(rng):
    cases = [[[]], [[7]], [[2, 1, 3]], [[3, 4, 5, 1, 3, None, 1]], [[0, 0, 0]], [[1, 100, None, 1]]]
    for n in (10, 500, 10000):
        cases.append([_wire(_rt(rng, n, 0, 10000))])
    cases.append([chain_tree(ints(rng, 10000, 0, 10000), "r")])
    cases.append([_wire(_zig_chain(ints(rng, 10000, 0, 10000)))])
    cases.append([ints(rng, 10000, 0, 10000)])  # complete tree
    cases.append([[10000] * 10000])
    return cases


def _inorder(root):
    out, st, cur = [], [], root
    while cur or st:
        while cur:
            st.append(cur)
            cur = cur["l"]
        cur = st.pop()
        out.append(cur["v"])
        cur = cur["r"]
    return out


def _postorder(root):
    out, st = [], [root] if root else []
    while st:
        x = st.pop()
        out.append(x["v"])
        for c in (x["l"], x["r"]):
            if c:
                st.append(c)
    out.reverse()
    return out


def _build_case(root):
    return [_inorder(root), _postorder(root)]


def _construct_cases(rng):
    cases = [[[5], [5]], [[2, 1], [2, 1]], [[1, 2], [2, 1]], [[-4, 7, 3], [-4, 3, 7]]]
    for n in (8, 300, 10000):
        vals = rng.sample(range(-100000, 100001), n)
        cases.append(_build_case(_rt(rng, n, values=vals)))
    vals = rng.sample(range(-100000, 100001), 10000)
    cases.append(_build_case(_zig_chain(vals)))
    cases.append(_build_case({"v": 0, "l": None, "r": None} if False else _rt(rng, 10000, values=list(range(10000)))))
    # left and right degenerate chains
    cases.append([vals, list(reversed(vals))])
    cases.append([list(reversed(vals)), vals])
    return cases


PROBLEMS = [
    problem(
        slug="middle-of-the-linked-list",
        title="Middle of the Linked List",
        difficulty="EASY",
        topics=["linked-list"],
        tags=["linked-list", "two-pointers"],
        statement="""
Given the head of a singly linked list, return the node that sits in the middle of it. The judge reads the list from the node you return to the end, so you effectively return the second half of the list, starting at its middle.

If the list has an even number of nodes there are two middle nodes; return the **second** one.
""",
        constraints="- `1 <=` number of nodes `<= 10^5`\n- `-100 <= Node.val <= 100`",
        hints=["You can count the nodes first, then walk half of them.", "Two pointers that move at different speeds find the middle in a single pass."],
        editorial="Advance `slow` by one node and `fast` by two. When `fast` runs out, `slow` stands on the middle (the second one for even lengths). O(n) time, O(1) space.",
        signature=fn("middleNode", [("head", "ListNode")], "ListNode"),
        samples=[([[10, 20, 30]], "Three nodes: the middle one starts the list 20, 30."), ([[4, 5, 6, 7]], "Even length: the second middle node is 6.")],
        hidden=_middle_cases,
        reference='''
class Solution:
    def middleNode(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        return slow
''',
    ),
    problem(
        slug="reverse-linked-list-ii",
        title="Reverse Linked List II",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["linked-list", "in-place"],
        statement="""
You get the head of a singly linked list and two positions `left <= right` (counting from 1). Reverse the nodes from position `left` through position `right`, keep everything before and after them where it is, and return the head of the resulting list.

Do it in one pass if you can.
""",
        constraints="- `1 <=` number of nodes `n <= 5 * 10^4`\n- `-500 <= Node.val <= 500`\n- `1 <= left <= right <= n`",
        hints=["Walk to the node just before position `left`.", "Repeatedly take the node after the segment's first node and move it to the front of the segment."],
        editorial="Use a dummy node before the head, stop at the node before `left`, then perform `right - left` head-insertions inside the segment. One pass, O(n) time, O(1) space.",
        signature=fn("reverseBetween", [("head", "ListNode"), ("left", "int"), ("right", "int")], "ListNode"),
        samples=[([[1, 2, 3, 4, 5, 6], 2, 5], "Positions 2..5 become 5, 4, 3, 2."), ([[9, 8], 1, 1], "A one-node segment changes nothing.")],
        hidden=_rev2_cases,
        reference='''
class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        pre = dummy
        for _ in range(left - 1):
            pre = pre.next
        cur = pre.next
        for _ in range(right - left):
            nxt = cur.next
            cur.next = nxt.next
            nxt.next = pre.next
            pre.next = nxt
        return dummy.next
''',
    ),
    problem(
        slug="rotate-list",
        title="Rotate List",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["linked-list", "two-pointers"],
        statement="""
Shift a linked list to the right by `k` places: each step takes the last node and moves it to the front. Return the head of the rotated list.

`k` may be larger than the length of the list, and the list may be empty.
""",
        constraints="- `0 <=` number of nodes `<= 5 * 10^4`\n- `-100 <= Node.val <= 100`\n- `0 <= k <= 2 * 10^9`",
        hints=["Rotating by the length changes nothing, so reduce `k` modulo the length.", "Link the tail to the head to form a ring, then cut it at the right place."],
        editorial="Count the nodes `n` and find the tail. With `k %= n`, the new tail is the node `n - k - 1` steps from the head; close the ring and cut after it. O(n) time, O(1) space.",
        signature=fn("rotateRight", [("head", "ListNode"), ("k", "int")], "ListNode"),
        samples=[([[1, 2, 3, 4], 1], "The 4 jumps to the front: 4, 1, 2, 3."), ([[1, 2, 3], 4], "4 mod 3 = 1 step: 3, 1, 2.")],
        hidden=_rotate_cases,
        reference='''
class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        n, tail = 1, head
        while tail.next:
            tail = tail.next
            n += 1
        k %= n
        if k == 0:
            return head
        new_tail = head
        for _ in range(n - k - 1):
            new_tail = new_tail.next
        new_head = new_tail.next
        new_tail.next = None
        tail.next = head
        return new_head
''',
    ),
    problem(
        slug="sort-list",
        title="Sort List",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["linked-list", "merge-sort", "sorting"],
        statement="""
Sort a singly linked list into non-decreasing order and return its head.

A good solution runs in `O(n log n)` time; a quadratic insertion sort is too slow for the largest lists.
""",
        constraints="- `0 <=` number of nodes `<= 5 * 10^4`\n- `-10^5 <= Node.val <= 10^5`",
        hints=["Merge sort suits linked lists well: splitting and merging need no random access.", "Split with slow/fast pointers, sort each half, then merge two sorted lists."],
        editorial="Top-down merge sort: cut the list in the middle, sort both halves, merge them. A bottom-up version avoids recursion and uses O(1) extra space. O(n log n) time.",
        signature=fn("sortList", [("head", "ListNode")], "ListNode"),
        samples=[([[4, 2, 1, 3]], "Sorted: 1, 2, 3, 4."), ([[0, -1, 0]], "Duplicates stay: -1, 0, 0.")],
        hidden=_sort_cases,
        reference='''
class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        nodes = []
        cur = head
        while cur:
            nodes.append(cur)
            cur = cur.next
        nodes.sort(key=lambda x: x.val)
        dummy = ListNode(0)
        tail = dummy
        for x in nodes:
            tail.next = x
            tail = x
        tail.next = None
        return dummy.next
''',
    ),
    problem(
        slug="symmetric-tree",
        title="Symmetric Tree",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "dfs", "bfs"],
        statement="""
A binary tree is symmetric if it is its own mirror image: reflecting it left-to-right gives back the same shape with the same values.

Given the `root`, return `true` if the tree is symmetric and `false` otherwise. An empty tree counts as symmetric.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-100 <= Node.val <= 100`\n- Tree depth `<= 5001`",
        hints=["Compare the left subtree with the right one, but cross-wise: outer with outer, inner with inner.", "Use a stack or queue of node pairs to avoid deep recursion."],
        editorial="Keep a stack of pairs `(a, b)`, starting with the two children of the root. A pair is fine if both are empty, or both exist with equal values; then push `(a.left, b.right)` and `(a.right, b.left)`. O(n).",
        signature=fn("isSymmetric", [("root", "TreeNode")], "boolean"),
        samples=[([[2, 5, 5, 8, 9, 9, 8]], "The two halves mirror each other."), ([[2, 5, 5, None, 7, None, 7]], "Both 7s hang on the same side, so the shapes are not mirrored.")],
        hidden=_symmetric_cases,
        reference='''
class Solution:
    def isSymmetric(self, root: Optional[TreeNode]) -> bool:
        if root is None:
            return True
        stack = [(root.left, root.right)]
        while stack:
            a, b = stack.pop()
            if a is None and b is None:
                continue
            if a is None or b is None or a.val != b.val:
                return False
            stack.append((a.left, b.right))
            stack.append((a.right, b.left))
        return True
''',
    ),
    problem(
        slug="path-sum",
        title="Path Sum",
        difficulty="EASY",
        topics=["trees"],
        tags=["tree", "dfs"],
        statement="""
Given a binary tree and an integer `targetSum`, decide whether some path that starts at the root and ends at a **leaf** has node values adding up to exactly `targetSum`. A leaf is a node with no children.

Return `true` if such a path exists. An empty tree has no paths.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-1000 <= Node.val <= 1000`\n- `-10^7 <= targetSum <= 10^7`\n- Tree depth `<= 10^4`",
        hints=["Carry the running sum down as you walk.", "Only compare against the target at leaves: a partial path that happens to hit the target does not count."],
        editorial="DFS with an explicit stack of `(node, sum so far)`; when a node has no children, test whether its sum equals the target. O(n) time.",
        signature=fn("hasPathSum", [("root", "TreeNode"), ("targetSum", "int")], "boolean"),
        samples=[([[5, 4, 8, 3, None, 2], 12], "5 + 4 + 3 = 12 ends at a leaf."), ([[5, 4], 5], "The sum 5 is reached at the root, which is not a leaf.")],
        hidden=_path_sum_cases,
        reference='''
class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        if root is None:
            return False
        stack = [(root, root.val)]
        while stack:
            node, s = stack.pop()
            if node.left is None and node.right is None:
                if s == targetSum:
                    return True
                continue
            if node.left:
                stack.append((node.left, s + node.left.val))
            if node.right:
                stack.append((node.right, s + node.right.val))
        return False
''',
    ),
    problem(
        slug="binary-tree-zigzag-level-order-traversal",
        title="Binary Tree Zigzag Level Order Traversal",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "bfs"],
        statement="""
Return the values of a binary tree level by level, from the root downward, but alternate the reading direction: the first level is read left to right, the second right to left, the third left to right again, and so on.

The result is a list with one inner list per level. An empty tree gives an empty list.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-100 <= Node.val <= 100`\n- Tree depth `<= 10^4`",
        hints=["Run an ordinary level-order BFS first.", "Reverse every second level, or fill it from the other end with a deque."],
        editorial="BFS one level at a time, collecting each level's values left to right, and reverse the list on odd levels. O(n) time.",
        signature=fn("zigzagLevelOrder", [("root", "TreeNode")], "list<list<int>>"),
        samples=[([[1, 2, 3, 4, 5, 6, 7]], "[[1], [3, 2], [4, 5, 6, 7]]."), ([[6, None, 8, None, 9]], "A path gives one value per level.")],
        hidden=_zigzag_cases,
        reference='''
class Solution:
    def zigzagLevelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        res = []
        level = [root] if root else []
        flip = False
        while level:
            vals = [n.val for n in level]
            res.append(vals[::-1] if flip else vals)
            flip = not flip
            level = [c for n in level for c in (n.left, n.right) if c]
        return res
''',
    ),
    problem(
        slug="house-robber-iii",
        title="House Robber III",
        difficulty="MEDIUM",
        topics=["trees", "dynamic-programming"],
        tags=["tree", "dp", "dfs"],
        statement="""
The houses of a neighbourhood are arranged as a binary tree; each node holds the amount of money in that house. A thief enters at the root. Two houses that are directly linked (parent and child) have a connected alarm, so robbing both on the same night triggers it.

Return the maximum amount of money that can be taken without ever robbing a parent and one of its children together.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `0 <= Node.val <= 10^4`\n- Tree depth `<= 10^4`",
        hints=["For each node keep two numbers: the best total if it is robbed, and the best if it is skipped.", "If a node is robbed, both children must be skipped; if it is skipped, each child is free to choose its better option."],
        editorial="Post-order DP. `rob(node) = node.val + skip(left) + skip(right)` and `skip(node) = max(rob, skip)(left) + max(rob, skip)(right)`. The answer is `max(rob, skip)` at the root. O(n), computed iteratively to survive deep trees.",
        signature=fn("rob", [("root", "TreeNode")], "int"),
        samples=[([[3, 2, 3, None, 3, None, 1]], "Rob the root plus the two bottom nodes: 3 + 3 + 1 = 7."), ([[1, 4, 4]], "Skip the root and take both children: 8.")],
        hidden=_rob_cases,
        reference='''
class Solution:
    def rob(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        order, stack = [], [root]
        while stack:
            n = stack.pop()
            order.append(n)
            if n.left:
                stack.append(n.left)
            if n.right:
                stack.append(n.right)
        res = {}
        for n in reversed(order):
            lr, ls = res.get(n.left, (0, 0))
            rr, rs = res.get(n.right, (0, 0))
            res[n] = (n.val + ls + rs, max(lr, ls) + max(rr, rs))
        return max(res[root])
''',
    ),
    problem(
        slug="construct-binary-tree-from-inorder-and-postorder-traversal",
        title="Construct Binary Tree from Inorder and Postorder Traversal",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["tree", "divide-and-conquer", "hash-map"],
        statement="""
Two arrays describe the same binary tree whose values are all different: `inorder` lists the nodes left subtree, node, right subtree; `postorder` lists them left subtree, right subtree, node.

Rebuild the tree and return its root.
""",
        constraints="- `1 <= inorder.length == postorder.length <= 10^4`\n- `-10^5 <= inorder[i], postorder[i] <= 10^5`\n- All values are distinct, and the two arrays are traversals of the same tree.\n- Tree depth `<= 10^4`",
        hints=["The last element of `postorder` is the root.", "Find the root in `inorder`: everything left of it is the left subtree. Build the right subtree before the left one when reading `postorder` backwards.", "A hash map from value to inorder index avoids repeated searching."],
        editorial="Walk `postorder` from the back; the first unused value is the root of the current range, its inorder position splits the range into left and right parts, and the right part is built first. With a value-to-index map this is O(n); an iterative stack version handles very deep trees.",
        signature=fn("buildTree", [("inorder", "int[]"), ("postorder", "int[]")], "TreeNode"),
        samples=[([[4, 2, 5, 1, 3], [4, 5, 2, 3, 1]], "Root 1, left subtree rooted at 2, right child 3."), ([[8], [8]], "One node.")],
        hidden=_construct_cases,
        reference='''
class Solution:
    def buildTree(self, inorder: List[int], postorder: List[int]) -> Optional[TreeNode]:
        n = len(postorder)
        root = TreeNode(postorder[-1])
        stack = [root]
        idx = n - 1
        for i in range(n - 2, -1, -1):
            node = TreeNode(postorder[i])
            parent = stack[-1]
            if parent.val != inorder[idx]:
                parent.right = node
            else:
                while stack and stack[-1].val == inorder[idx]:
                    parent = stack.pop()
                    idx -= 1
                parent.left = node
            stack.append(node)
        return root
''',
    ),
]
