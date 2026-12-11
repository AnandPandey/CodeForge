"""
NeetCode 150 problems that exercise each judge feature. Also the reference
example for authors of the other problemset modules.

Statements are original CodeForge writing; the problems themselves are the
well-known tasks listed in the NeetCode 150 (metadata: content/vendor, MIT).
"""
from cf import problem, fn, cls, roundtrip, ints, distinct, random_tree, bst


def _two_sum_cases(rng):
    cases = []
    for n in [2, 3, 10, 100, 1000, 5000, 10000]:
        # Values are multiples of 4 except the answer pair (residues 1 and 2), so the answer is unique.
        nums = [4 * v for v in rng.sample(range(-250000, 250000), n)]
        i, j = rng.sample(range(n), 2)
        nums[i] = 4 * rng.randint(-250000, 250000) + 1
        nums[j] = 4 * rng.randint(-250000, 250000) + 2
        cases.append([nums, nums[i] + nums[j]])
    return cases


def _cycle_cases(rng):
    cases = [[[[1], -1]], [[[1], 0]], [[[1, 2], 0]], [[[], -1]]]
    for n in [10, 100, 5000, 10000]:
        vals = ints(rng, n, -100000, 100000)
        cases.append([[vals, rng.randint(-1, n - 1)]])
        cases.append([[vals, -1]])
    return cases


def _random_list(rng, n):
    return [[rng.randint(-10000, 10000), rng.choice([None, rng.randrange(n)])] for _ in range(n)]


def _graph(rng, n, p):
    adj = [set() for _ in range(n)]
    # spanning chain keeps it connected
    order = list(range(n))
    rng.shuffle(order)
    for a, b in zip(order, order[1:]):
        adj[a].add(b)
        adj[b].add(a)
    for a in range(n):
        for b in range(a + 1, n):
            if rng.random() < p:
                adj[a].add(b)
                adj[b].add(a)
    return [sorted(x + 1 for x in s) for s in adj]


def _lca_cases(rng):
    cases = []
    for n in [2, 5, 20, 200, 2000, 10000]:
        vals = distinct(rng, n, -10**9, 10**9)
        tree = bst(rng, vals)
        p, q = rng.sample(vals, 2)
        cases.append([tree, p, q])
        cases.append([tree, vals[0], rng.choice(vals[1:])])
    return cases


def _min_stack_ops(rng, n):
    ops, args, size = ["MinStack"], [[]], 0
    for _ in range(n):
        choices = ["push"] + (["pop", "top", "getMin"] if size else [])
        op = rng.choice(choices)
        ops.append(op)
        if op == "push":
            args.append([rng.randint(-2**31, 2**31 - 1)])
            size += 1
        else:
            args.append([])
            size -= op == "pop"
    return [ops, args]


PROBLEMS = [
    problem(
        slug="two-sum",
        title="Two Sum",
        difficulty="EASY",
        topics=["arrays-hashing"],
        tags=["hash-map", "array"],
        statement="""
Given an integer array `nums` and an integer `target`, return the indices of the two different elements whose sum equals `target`.

Exactly one such pair exists in every input. You may return the two indices in either order.
""",
        constraints="- `2 <= nums.length <= 10^4`\n- `-10^9 <= nums[i], target <= 10^9`\n- Exactly one valid answer exists.",
        hints=["For each value x, which value would complete the pair?", "A hash map from value to index answers that in O(1)."],
        editorial="Scan once while remembering `value -> index`. When `target - x` has been seen, the two indices are the answer. O(n) time and space.",
        signature=fn("twoSum", [("nums", "int[]"), ("target", "int")], "int[]"),
        checker="ANY_ORDER",
        samples=[([[2, 7, 11, 15], 9], "2 + 7 = 9, at indices 0 and 1."), ([[3, 2, 4], 6], "2 + 4 = 6.")],
        hidden=_two_sum_cases,
        reference='''
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen = {}
        for i, x in enumerate(nums):
            if target - x in seen:
                return [seen[target - x], i]
            seen[x] = i
        return []
''',
    ),
    problem(
        slug="reverse-linked-list",
        title="Reverse Linked List",
        difficulty="EASY",
        topics=["linked-list"],
        tags=["linked-list", "recursion"],
        statement="Given the `head` of a singly linked list, reverse the list and return the new head.",
        constraints="- `0 <=` number of nodes `<= 5000`\n- `-5000 <= Node.val <= 5000`",
        hints=["Walk the list once, pointing each node at the node before it."],
        editorial="Keep `prev` and `cur`; save `cur.next`, point `cur.next` at `prev`, advance both. O(n) time, O(1) space.",
        signature=fn("reverseList", [("head", "ListNode")], "ListNode"),
        samples=[([[1, 2, 3, 4, 5]], "The list read backwards."), ([[1, 2]], "Two nodes swap."), ([[]], "An empty list stays empty.")],
        hidden=lambda rng: [[[7]], [ints(rng, 10, -5000, 5000)], [ints(rng, 1000, -5000, 5000)], [ints(rng, 5000, -5000, 5000)], [[0] * 5000], [list(range(-2500, 2500))]],
        reference='''
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev = None
        while head:
            head.next, prev, head = prev, head, head.next
        return prev
''',
    ),
    problem(
        slug="linked-list-cycle",
        title="Linked List Cycle",
        difficulty="EASY",
        topics=["linked-list", "two-pointers"],
        tags=["linked-list", "fast-slow-pointers"],
        statement="""
Given `head`, the first node of a singly linked list, decide whether the list contains a cycle — that is, whether following `next` pointers ever reaches a node that was already visited.

In the tests, a list is written as its values plus the index of the node that the last node points back to (`-1` for no cycle). Your function only receives `head`.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-10^5 <= Node.val <= 10^5`",
        hints=["Use O(1) extra memory: move one pointer twice as fast as the other."],
        editorial="Floyd's tortoise and hare: if the fast pointer ever meets the slow one there is a cycle; if it reaches the end there is none.",
        signature=fn("hasCycle", [("head", "ListNodeCycle")], "boolean"),
        samples=[([[[3, 2, 0, -4], 1]], "The tail links back to the node at index 1."), ([[[1], -1]], "A single node without a cycle.")],
        hidden=_cycle_cases,
        reference='''
class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow, fast = slow.next, fast.next.next
            if slow is fast:
                return True
        return False
''',
    ),
    problem(
        slug="reorder-list",
        title="Reorder List",
        difficulty="MEDIUM",
        topics=["linked-list"],
        tags=["linked-list", "two-pointers"],
        statement="""
A linked list `L0 → L1 → … → Ln` must be rearranged **in place** into `L0 → Ln → L1 → Ln-1 → L2 → …`.

Only relink nodes; do not change their values. The function returns nothing — the judge reads the list starting from `head` after your function returns.
""",
        constraints="- `1 <=` number of nodes `<= 5 * 10^4`\n- `1 <= Node.val <= 1000`",
        hints=["Find the middle, reverse the second half, then merge the two halves alternately."],
        editorial="Split at the middle with slow/fast pointers, reverse the second half, then interleave. O(n) time, O(1) space.",
        signature=fn("reorderList", [("head", "ListNode")], "void", output_param=0),
        samples=[([[1, 2, 3, 4]], "1, 4, 2, 3."), ([[1, 2, 3, 4, 5]], "1, 5, 2, 4, 3.")],
        hidden=lambda rng: [[[1]], [[1, 2]], [ints(rng, 7, 1, 1000)], [ints(rng, 1000, 1, 1000)], [ints(rng, 50000, 1, 1000)], [list(range(1, 1001))]],
        reference='''
class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        slow, fast = head, head.next
        while fast and fast.next:
            slow, fast = slow.next, fast.next.next
        second, slow.next, prev = slow.next, None, None
        while second:
            second.next, prev, second = prev, second, second.next
        first, second = head, prev
        while second:
            n1, n2 = first.next, second.next
            first.next, second.next = second, n1
            first, second = n1, n2
''',
    ),
    problem(
        slug="copy-list-with-random-pointer",
        title="Copy List With Random Pointer",
        difficulty="MEDIUM",
        topics=["linked-list", "arrays-hashing"],
        tags=["linked-list", "hash-map"],
        statement="""
Each node of a linked list has a `next` pointer and an extra `random` pointer that may point to any node of the list or to `null`.

Return a **deep copy**: brand-new nodes with the same values, whose `next` and `random` pointers mirror the original structure. No pointer in the copy may point into the original list.

Tests write each node as `[val, index of the node its random pointer targets]` (`null` when it points nowhere).
""",
        constraints="- `0 <= n <= 1000`\n- `-10^4 <= Node.val <= 10^4`",
        hints=["Map every original node to its copy first, then wire the pointers."],
        editorial="Two passes with a hash map from original to copy (O(n) space), or interleave copies into the original list for O(1) extra space.",
        signature=fn("copyRandomList", [("head", "RandomList")], "RandomList"),
        samples=[([[[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]], "The copy has the same shape."), ([[[3, None], [3, 0], [3, None]]], "Equal values, different nodes.")],
        hidden=lambda rng: [[[]], [[[1, 0]]], [_random_list(rng, 10)], [_random_list(rng, 300)], [_random_list(rng, 1000)]],
        reference='''
class Solution:
    def copyRandomList(self, head: Optional[Node]) -> Optional[Node]:
        copies = {None: None}
        cur = head
        while cur:
            copies[cur] = Node(cur.val)
            cur = cur.next
        cur = head
        while cur:
            copies[cur].next = copies[cur.next]
            copies[cur].random = copies[cur.random]
            cur = cur.next
        return copies[head]
''',
    ),
    problem(
        slug="clone-graph",
        title="Clone Graph",
        difficulty="MEDIUM",
        topics=["graphs"],
        tags=["graph", "bfs", "dfs", "hash-map"],
        statement="""
You are given a reference to one node of a connected, undirected graph. Every node has an integer `val` and a list of `neighbors`. Return a **deep copy** of the whole graph (a reference to the copy of the given node).

Node values are `1..n`, the given node has value `1`, and tests describe the graph as an adjacency list where entry `i` lists the neighbours of node `i + 1`.
""",
        constraints="- `0 <= n <= 100`\n- No repeated edges and no self-loops.\n- The graph is connected.",
        hints=["Keep a map from original node to its copy so cycles are handled."],
        editorial="BFS or DFS from the given node; create each node's copy the first time it is seen and append copied neighbours. O(V + E).",
        signature=fn("cloneGraph", [("node", "GraphNode")], "GraphNode"),
        samples=[([[[2, 4], [1, 3], [2, 4], [1, 3]]], "A 4-cycle."), ([[[]]], "One node with no neighbours."), ([[]], "An empty graph.")],
        hidden=lambda rng: [[[[2], [1]]], [_graph(rng, 10, 0.2)], [_graph(rng, 50, 0.1)], [_graph(rng, 100, 0.05)], [_graph(rng, 100, 0.5)]],
        reference='''
class Solution:
    def cloneGraph(self, node: Optional[Node]) -> Optional[Node]:
        if node is None:
            return None
        copies = {node: Node(node.val)}
        queue = deque([node])
        while queue:
            cur = queue.popleft()
            for nb in cur.neighbors:
                if nb not in copies:
                    copies[nb] = Node(nb.val)
                    queue.append(nb)
                copies[cur].neighbors.append(copies[nb])
        return copies[node]
''',
    ),
    problem(
        slug="lowest-common-ancestor-of-a-binary-search-tree",
        title="Lowest Common Ancestor of a Binary Search Tree",
        difficulty="MEDIUM",
        topics=["trees"],
        tags=["binary-search-tree", "tree"],
        statement="""
Given the `root` of a binary search tree with distinct values and two of its nodes `p` and `q`, return their **lowest common ancestor**: the deepest node that has both `p` and `q` as descendants (a node counts as a descendant of itself).

Tests give `p` and `q` by value; the judge passes you the actual nodes and prints the subtree rooted at the node you return.
""",
        constraints="- `2 <=` number of nodes `<= 10^5`\n- All values are distinct.\n- `p != q`, and both are in the tree.",
        hints=["Use the BST ordering: if both values are smaller than the current node, the answer is in the left subtree."],
        editorial="Walk down from the root: go left while both values are smaller, right while both are larger; the first node where they split (or that equals one of them) is the answer. O(h).",
        signature=fn("lowestCommonAncestor", [("root", "TreeNode"), ("p", "TreeNodeRef"), ("q", "TreeNodeRef")], "TreeNode"),
        samples=[([[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8], "2 and 8 are on different sides of 6."), ([[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4], "2 is an ancestor of 4.")],
        hidden=_lca_cases,
        reference='''
class Solution:
    def lowestCommonAncestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
        node = root
        while True:
            if p.val < node.val and q.val < node.val:
                node = node.left
            elif p.val > node.val and q.val > node.val:
                node = node.right
            else:
                return node
''',
    ),
    problem(
        slug="min-stack",
        title="Min Stack",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["stack", "design"],
        statement="""
Design a stack that also reports its minimum element in constant time. Implement `MinStack`:

- `MinStack()` creates an empty stack.
- `push(val)` pushes `val`.
- `pop()` removes the top element.
- `top()` returns the top element.
- `getMin()` returns the smallest element currently in the stack.

Every operation must run in O(1). `pop`, `top` and `getMin` are only called on a non-empty stack.

Tests list the operations and their arguments; the expected output lists each operation's return value (`null` for operations that return nothing).
""",
        constraints="- `-2^31 <= val <= 2^31 - 1`\n- At most `3 * 10^4` calls.",
        hints=["Store, next to every element, the minimum of the stack up to and including it."],
        editorial="Keep a second stack of running minimums (or pairs `(value, minSoFar)`); every operation touches only the top. O(1) each.",
        signature=cls("MinStack", [], [("push", [("val", "int")], "void"), ("pop", [], "void"), ("top", [], "int"), ("getMin", [], "int")]),
        samples=[
            ([["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"], [[], [-2], [0], [-3], [], [], [], []]], "The minimum goes from -3 back to -2 after the pop."),
        ],
        hidden=lambda rng: [_min_stack_ops(rng, n) for n in [5, 20, 200, 2000, 30000]],
        reference='''
class MinStack:
    def __init__(self):
        self.stack = []

    def push(self, val: int) -> None:
        self.stack.append((val, min(val, self.stack[-1][1]) if self.stack else val))

    def pop(self) -> None:
        self.stack.pop()

    def top(self) -> int:
        return self.stack[-1][0]

    def getMin(self) -> int:
        return self.stack[-1][1]
''',
    ),
    problem(
        slug="serialize-and-deserialize-binary-tree",
        title="Serialize and Deserialize Binary Tree",
        difficulty="HARD",
        topics=["trees"],
        tags=["tree", "design", "bfs", "dfs"],
        statement="""
Design a `Codec` that converts a binary tree to a string (`serialize`) and back (`deserialize`). Any string format is allowed, as long as `deserialize(serialize(root))` rebuilds a tree with exactly the same shape and values.

The judge serializes with one `Codec` instance, deserializes with another, and compares the rebuilt tree with the original.
""",
        constraints="- `0 <=` number of nodes `<= 10^4`\n- `-1000 <= Node.val <= 1000`",
        hints=["A preorder traversal that writes a marker for every missing child is enough to rebuild the tree."],
        editorial="Preorder DFS writing `#` for null children, joined by commas; deserialize by consuming tokens in the same order. Iterative BFS avoids deep recursion. O(n).",
        signature=roundtrip("Codec", "serialize", "deserialize", "TreeNode"),
        samples=[([[1, 2, 3, None, None, 4, 5]], "Any format works if the tree comes back unchanged."), ([[]], "The empty tree.")],
        hidden=lambda rng: [[[1]], [random_tree(rng, 10, -1000, 1000)], [random_tree(rng, 1000, -1000, 1000)], [random_tree(rng, 10000, -1000, 1000)], [[-1000, None, 1000]], [bst(rng, list(range(500)))]],
        reference='''
class Codec:
    def serialize(self, root: Optional[TreeNode]) -> str:
        out, q = [], deque([root])
        while q:
            node = q.popleft()
            if node is None:
                out.append("#")
                continue
            out.append(str(node.val))
            q.append(node.left)
            q.append(node.right)
        return ",".join(out)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        tokens = data.split(",")
        if tokens[0] == "#":
            return None
        root = TreeNode(int(tokens[0]))
        q, i = deque([root]), 1
        while q:
            node = q.popleft()
            for side in ("left", "right"):
                if tokens[i] != "#":
                    child = TreeNode(int(tokens[i]))
                    setattr(node, side, child)
                    q.append(child)
                i += 1
        return root
''',
    ),
]
