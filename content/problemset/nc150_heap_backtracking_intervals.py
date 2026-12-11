"""
NeetCode 150: Heap / Priority Queue, Backtracking and Intervals.

Statements are original CodeForge writing; the problems themselves are the
well-known tasks listed in the NeetCode 150 (metadata: content/vendor, MIT).
"""
from cf import problem, fn, cls, ints, distinct, grid


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def _kth_stream_ops(rng, k, n, adds, lo=-10**4, hi=10**4):
    nums = ints(rng, n, lo, hi)
    ops = ["KthLargest"] + ["add"] * adds
    args = [[k, nums]] + [[rng.randint(lo, hi)] for _ in range(adds)]
    return [ops, args]


def _kth_stream_cases(rng):
    return [
        _kth_stream_ops(rng, 1, 0, 5),
        [["KthLargest", "add", "add", "add"], [[2, [5]], [5], [5], [5]]],
        _kth_stream_ops(rng, 4, 3, 20, -5, 5),
        _kth_stream_ops(rng, 3, 50, 100, 7, 7),
        _kth_stream_ops(rng, 1, 10**4, 10**4),
        _kth_stream_ops(rng, 5000, 10**4, 10**4),
        _kth_stream_ops(rng, 10**4, 10**4, 10**4),
        _kth_stream_ops(rng, 10**4, 9999, 10**4),
        _kth_stream_ops(rng, 100, 200, 10**4, -10, 10),
    ]


def _k_closest(rng, n, k, lo=-10**4, hi=10**4):
    while True:
        pts = [[rng.randint(lo, hi), rng.randint(lo, hi)] for _ in range(n)]
        d = sorted(x * x + y * y for x, y in pts)
        if k == n or d[k - 1] != d[k]:
            return [pts, k]


def _k_closest_cases(rng):
    return [
        [[[0, 0]], 1],
        [[[3, -4], [-3, 4], [5, 0]], 3],
        _k_closest(rng, 10, 3, -5, 5),
        _k_closest(rng, 100, 1),
        _k_closest(rng, 1000, 999),
        _k_closest(rng, 10**4, 1),
        _k_closest(rng, 10**4, 5000),
        _k_closest(rng, 10**4, 9999),
        [[[1, 1]] * 50, 50],
    ]


def _twitter_ops(rng, n_ops, n_users, p_post=0.3):
    ids = rng.sample(range(0, 10**4 + 1), 10**4 + 1)
    following = {u: set() for u in range(1, n_users + 1)}
    ops, args = ["Twitter"], [[]]
    for _ in range(n_ops):
        r = rng.random()
        u = rng.randint(1, n_users)
        if r < p_post and ids:
            ops.append("postTweet")
            args.append([u, ids.pop()])
        elif r < p_post + 0.4:
            ops.append("getNewsFeed")
            args.append([u])
        elif n_users > 1 and r < p_post + 0.55:
            v = rng.randint(1, n_users)
            while v == u:
                v = rng.randint(1, n_users)
            following[u].add(v)
            ops.append("follow")
            args.append([u, v])
        elif n_users > 1:
            if following[u] and rng.random() < 0.8:
                v = rng.choice(sorted(following[u]))
            else:
                v = rng.randint(1, n_users)
                while v == u:
                    v = rng.randint(1, n_users)
            following[u].discard(v)
            ops.append("unfollow")
            args.append([u, v])
        else:
            ops.append("getNewsFeed")
            args.append([u])
    return [ops, args]


def _twitter_cases(rng):
    many = ["Twitter"] + ["postTweet"] * 15 + ["getNewsFeed", "follow", "postTweet", "getNewsFeed", "getNewsFeed"]
    many_args = [[]] + [[1, 100 + i] for i in range(15)] + [[1], [2, 1], [2, 7], [2], [3]]
    return [
        [["Twitter", "getNewsFeed"], [[], [1]]],
        [many, many_args],
        [["Twitter", "follow", "unfollow", "unfollow", "postTweet", "getNewsFeed"], [[], [3, 4], [3, 4], [3, 4], [4, 9], [3]]],
        _twitter_ops(rng, 30, 3),
        _twitter_ops(rng, 300, 10),
        _twitter_ops(rng, 3000, 500),
        _twitter_ops(rng, 3 * 10**4, 500),
        _twitter_ops(rng, 3 * 10**4, 8, 0.33),
        _twitter_ops(rng, 3 * 10**4, 1, 0.33),
    ]


def _median_ops(rng, n, lo=-10**5, hi=10**5, values=None):
    ops, args, size = ["MedianFinder"], [[]], 0
    vals = iter(values) if values is not None else None
    for _ in range(n):
        if size and rng.random() < 0.4:
            ops.append("findMedian")
            args.append([])
        else:
            ops.append("addNum")
            args.append([next(vals) if vals else rng.randint(lo, hi)])
            size += 1
    return [ops, args]


def _median_cases(rng):
    return [
        [["MedianFinder", "addNum", "findMedian"], [[], [-100000], []]],
        [["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"], [[], [100000], [-100000], [], [0], []]],
        _median_ops(rng, 20, -5, 5),
        _median_ops(rng, 1000),
        _median_ops(rng, 5 * 10**4),
        _median_ops(rng, 5 * 10**4, values=range(-10**5, 10**5)),
        _median_ops(rng, 5 * 10**4, values=range(10**5, -10**5, -1)),
        _median_ops(rng, 5 * 10**4, 42, 42),
    ]


def _comb_sum(rng, n, lo, hi, target):
    while True:
        cands = rng.sample(range(lo, hi + 1), n)
        if _count_comb(sorted(cands), target) < 150:
            return [cands, target]


def _count_comb(cands, target):
    ways = [1] + [0] * target
    for c in cands:
        for t in range(c, target + 1):
            ways[t] += ways[t - c]
    return ways[target]


def _intervals_sorted_disjoint(rng, n, lo, hi):
    pts = sorted(rng.sample(range(lo, hi + 1), 2 * n))
    return [[pts[2 * i], pts[2 * i + 1]] for i in range(n)]


def _insert_cases(rng):
    big = _intervals_sorted_disjoint(rng, 10**4, 0, 10**5)
    mid = _intervals_sorted_disjoint(rng, 1000, 0, 10**5)
    return [
        [[], [4, 9]],
        [[[2, 5]], [5, 8]],
        [[[2, 5]], [6, 8]],
        [[[10, 20]], [0, 3]],
        [[[1, 2], [4, 6], [8, 9]], [0, 10**5]],
        [[[1, 2], [4, 6], [8, 9]], [6, 8]],
        [[[0, 0], [3, 3]], [1, 2]],
        [mid, [rng.randint(0, 50000), rng.randint(50000, 10**5)]],
        [big, [big[3000][1], big[3000][1]]],
        [big, [big[0][0], big[-1][1]]],
        [big, [10**5, 10**5]] if big[-1][1] < 10**5 else [big, [0, 0]],
    ]


def _merge_cases(rng):
    def rand(n, hi, maxlen):
        out = []
        for _ in range(n):
            s = rng.randint(0, hi)
            out.append([s, min(hi, s + rng.randint(0, maxlen))])
        return out
    return [
        [[[5, 5]]],
        [[[1, 4], [4, 6]]],
        [[[0, 10**4], [1, 2], [3, 4]]],
        [[[7, 9]] * 20],
        [rand(10, 50, 6)],
        [rand(1000, 10**4, 5)],
        [rand(10**4, 10**4, 2)],
        [rand(10**4, 10**4, 0)],
        [[[i * 3, i * 3 + 1] for i in range(3333)][::-1]],
    ]


def _overlap_rand(rng, n, lo, hi, maxlen):
    out = []
    for _ in range(n):
        s = rng.randint(lo, hi - 1)
        out.append([s, min(hi, s + rng.randint(1, maxlen))])
    return out


def _meeting_rand(rng, n, maxlen, hi=10**6):
    return [[s, s + rng.randint(1, maxlen)] for s in (rng.randint(0, hi - maxlen) for _ in range(n))]


def _min_interval_cases(rng):
    def rand(n, q, hi, maxlen):
        iv = []
        for _ in range(n):
            a = rng.randint(1, hi)
            iv.append([a, min(hi, a + rng.randint(0, maxlen))])
        return [iv, ints(rng, q, 1, hi)]
    return [
        [[[1, 1]], [1, 2]],
        [[[3, 3], [1, 10**7]], [3, 10**7, 1]],
        [[[5, 9]], [4, 10]],
        rand(10, 10, 30, 10),
        rand(1000, 1000, 10**4, 50),
        rand(5 * 10**4, 5 * 10**4, 10**7, 10**4),
        rand(5 * 10**4, 5 * 10**4, 10**7, 10**6),
        [[[1, 10**7]] * 1000, ints(rng, 1000, 1, 10**7)],
    ]


def _walk(rng, m, n, length):
    while True:
        r, c = rng.randrange(m), rng.randrange(n)
        path, seen = [(r, c)], {(r, c)}
        while len(path) < length:
            nxt = [(r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if 0 <= r + dr < m and 0 <= c + dc < n and (r + dr, c + dc) not in seen]
            if not nxt:
                break
            r, c = rng.choice(nxt)
            path.append((r, c))
            seen.add((r, c))
        if len(path) == length:
            return path


def _word_planted(rng, m, n, length, alphabet):
    board = grid(rng, m, n, alphabet)
    path = _walk(rng, m, n, length)
    word = "".join(rng.choice(alphabet) for _ in range(length))
    for (r, c), ch in zip(path, word):
        board[r][c] = ch
    return [board, word]


def _word_search_cases(rng):
    upper, lower = "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"
    corner_b = [["A"] * 6 for _ in range(6)]
    corner_b[5][5] = "B"
    return [
        [[["a"]], "a"],
        [[["a"]], "A"],
        [[["a", "b"], ["c", "d"]], "abdca"],
        [[["a", "b"], ["c", "d"]], "abdc"],
        [[["a", "b"], ["c", "d"]], "abcd"],
        [[["A"] * 6 for _ in range(6)], "A" * 15],
        _word_planted(rng, 6, 6, 15, "AB"),
        _word_planted(rng, 6, 6, 15, upper + lower),
        _word_planted(rng, 5, 6, 12, "xyXY"),
        [grid(rng, 6, 6, "AB"), "".join(rng.choice("AB") for _ in range(15))],
        [grid(rng, 6, 6, "aAbB"), "".join(rng.choice("aAbB") for _ in range(15))],
        [corner_b, "A" * 14 + "B"],
    ]


# ---------------------------------------------------------------------------
# Problems
# ---------------------------------------------------------------------------
PROBLEMS = [
    # ------------------------------------------------------------------ heap
    problem(
        slug="kth-largest-element-in-a-stream",
        title="Kth Largest Element in a Stream",
        difficulty="EASY",
        topics=["heap"],
        tags=["heap", "design"],
        statement="""
Build a class that keeps track of the `k`-th largest value of a growing collection of integers. Values are counted with repetition, so in `[4, 4, 1]` both the first and the second largest are `4`.

Implement `KthLargest`:

- `KthLargest(k, nums)` stores `k` and the starting values `nums`.
- `add(val)` inserts `val` and returns the `k`-th largest value among everything inserted so far (including `nums`).

It is guaranteed that every `add` call sees at least `k` values after the insertion.

Tests list the operations and their arguments; the expected output lists each operation's return value (`null` for the constructor).
""",
        constraints="- `0 <= nums.length <= 10^4`\n- `1 <= k <= nums.length + 1`\n- `-10^4 <= nums[i], val <= 10^4`\n- At most `10^4` calls to `add`.",
        hints=["Only the `k` largest values can ever be the answer; the rest can be thrown away.", "A min-heap of size `k` exposes the `k`-th largest at its top."],
        editorial="Keep a min-heap holding the `k` largest values seen. On `add`, push the value and pop while the heap is larger than `k`; the top is the answer. Each `add` costs O(log k), construction O(n log k).",
        signature=cls("KthLargest", [("k", "int"), ("nums", "int[]")], [("add", [("val", "int")], "int")]),
        samples=[
            ([["KthLargest", "add", "add", "add", "add"], [[2, [8, 1, 6]], [3], [10], [9], [-2]]], "With k = 2 the answers are 6, 8, 9 and 9."),
        ],
        hidden=_kth_stream_cases,
        reference='''
class KthLargest:
    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.heap = list(nums)
        heapq.heapify(self.heap)
        while len(self.heap) > k:
            heapq.heappop(self.heap)

    def add(self, val: int) -> int:
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, val)
        elif val > self.heap[0]:
            heapq.heapreplace(self.heap, val)
        return self.heap[0]
''',
    ),
    problem(
        slug="last-stone-weight",
        title="Last Stone Weight",
        difficulty="EASY",
        topics=["heap"],
        tags=["heap", "simulation"],
        statement="""
You have a pile of stones with positive integer weights `stones[i]`. Repeat the following while at least two stones remain:

- Take the two heaviest stones, with weights `x <= y`.
- If `x == y`, both are destroyed.
- Otherwise the lighter one is destroyed and the heavier one now weighs `y - x`.

Return the weight of the stone left at the end, or `0` if no stone remains.
""",
        constraints="- `1 <= stones.length <= 30`\n- `1 <= stones[i] <= 1000`",
        hints=["You repeatedly need the current two largest values.", "Python's `heapq` is a min-heap; store negated weights."],
        editorial="Put all weights in a max-heap. Pop two, push back their difference if non-zero, and repeat until at most one stone is left. O(n log n).",
        signature=fn("lastStoneWeight", [("stones", "int[]")], "int"),
        samples=[([[5, 3, 9, 4]], "9 and 5 leave 4; 4 and 4 vanish; 3 is left."), ([[6, 6]], "The only two stones destroy each other.")],
        hidden=lambda rng: [[[1]], [[1000]], [[2, 2, 2]], [[7] * 30], [ints(rng, 5, 1, 10)], [ints(rng, 30, 1, 1000)], [ints(rng, 30, 990, 1000)], [list(range(1, 31))], [[1000] + [1] * 29]],
        reference='''
class Solution:
    def lastStoneWeight(self, stones: List[int]) -> int:
        heap = [-s for s in stones]
        heapq.heapify(heap)
        while len(heap) > 1:
            y = -heapq.heappop(heap)
            x = -heapq.heappop(heap)
            if y != x:
                heapq.heappush(heap, -(y - x))
        return -heap[0] if heap else 0
''',
    ),
    problem(
        slug="k-closest-points-to-origin",
        title="K Closest Points to Origin",
        difficulty="MEDIUM",
        topics=["heap"],
        tags=["heap", "sorting", "geometry"],
        statement="""
You are given points on a plane, `points[i] = [x_i, y_i]`, and an integer `k`. Return the `k` points that lie closest to the origin `(0, 0)` by ordinary Euclidean distance.

The points may be returned in any order. Every test is built so that the set of `k` closest points is unique.
""",
        constraints="- `1 <= k <= points.length <= 10^4`\n- `-10^4 <= x_i, y_i <= 10^4`",
        hints=["Comparing `x*x + y*y` is enough; square roots are unnecessary.", "A max-heap of size `k` keyed on distance keeps the best candidates seen so far."],
        editorial="Push each point into a max-heap keyed on squared distance and pop whenever the heap exceeds `k`. What remains is the answer. O(n log k). Sorting by squared distance (O(n log n)) or quickselect (average O(n)) also work.",
        signature=fn("kClosest", [("points", "int[][]"), ("k", "int")], "int[][]"),
        checker="ANY_ORDER",
        samples=[([[[2, 2], [-1, 0], [4, -3], [0, 3]], 2], "Squared distances are 8, 1, 25 and 9; the two smallest are 1 and 8."), ([[[6, 1], [-2, -5]], 1], "37 versus 29.")],
        hidden=_k_closest_cases,
        reference='''
class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        heap = []
        for x, y in points:
            d = -(x * x + y * y)
            if len(heap) < k:
                heapq.heappush(heap, (d, x, y))
            elif d > heap[0][0]:
                heapq.heapreplace(heap, (d, x, y))
        return [[x, y] for _, x, y in heap]
''',
    ),
    problem(
        slug="kth-largest-element-in-an-array",
        title="Kth Largest Element in an Array",
        difficulty="MEDIUM",
        topics=["heap"],
        tags=["heap", "quickselect", "sorting"],
        statement="""
Given an integer array `nums` and an integer `k`, return the value that would sit at position `k` if the array were sorted from largest to smallest (positions counted from 1). Duplicates count separately: in `[5, 5, 2]` the second largest is `5`.

Try to do better than sorting the whole array.
""",
        constraints="- `1 <= k <= nums.length <= 10^5`\n- `-10^4 <= nums[i] <= 10^4`",
        hints=["A min-heap that never holds more than `k` values ends with the answer at its top.", "Quickselect partitions around a pivot and only recurses into one side."],
        editorial="Keep a size-`k` min-heap: O(n log k). Quickselect with a random pivot and three-way partition runs in average O(n). Because values are small, counting sort over the value range is another O(n + range) option.",
        signature=fn("findKthLargest", [("nums", "int[]"), ("k", "int")], "int"),
        samples=[([[7, 1, 9, 4, 4], 3], "Sorted descending: 9, 7, 4, 4, 1."), ([[-3, -3, -8], 2], "The two largest are both -3.")],
        hidden=lambda rng: [
            [[42], 1],
            [[2, 1], 2],
            [[0] * 1000, 500],
            [ints(rng, 10, -10, 10), 4],
            [ints(rng, 10**5, -10**4, 10**4), 1],
            [ints(rng, 10**5, -10**4, 10**4), 10**5],
            [ints(rng, 10**5, -10**4, 10**4), 50000],
            [list(range(-10**4, 10**4)) * 5, 12345],
            [ints(rng, 10**5, 0, 3), 77777],
        ],
        reference='''
class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        return heapq.nlargest(k, nums)[-1]
''',
    ),
    problem(
        slug="task-scheduler",
        title="Task Scheduler",
        difficulty="MEDIUM",
        topics=["heap", "greedy"],
        tags=["heap", "greedy", "counting"],
        statement="""
A processor must execute a list of tasks, each labelled with an uppercase letter. Every task takes exactly one time unit, and in each unit the processor either runs one task or stays idle. Tasks may run in any order.

There is a cooling rule: two tasks with the **same** label must be separated by at least `n` time units (so after running an `A` at time `t`, the next `A` may run no earlier than `t + n + 1`).

Return the minimum total number of time units needed to finish all tasks.
""",
        constraints="- `1 <= tasks.length <= 10^4`\n- `tasks[i]` is an uppercase English letter.\n- `0 <= n <= 100`",
        hints=["The most frequent label dictates the skeleton of the schedule.", "Count how many labels share that top frequency."],
        editorial="Let `f` be the highest frequency and `m` the number of labels with that frequency. The frequent labels form `f - 1` blocks of length `n + 1` followed by a final block of length `m`, so the answer is `max(len(tasks), (f - 1) * (n + 1) + m)`. A max-heap simulation with a cooldown queue gives the same result.",
        signature=fn("leastInterval", [("tasks", "char[]"), ("n", "int")], "int"),
        samples=[([["X", "X", "Y", "X", "Z"], 2], "X Y Z X idle idle X: three X's need two gaps of two."), ([["P", "Q", "P", "Q"], 0], "No cooldown, so no idling.")],
        hidden=lambda rng: [
            [["A"], 100],
            [["B"] * 10**4, 100],
            [["C"] * 10**4, 0],
            [[chr(65 + i) for i in range(26)], 100],
            [[chr(65 + i) for i in range(26)] * 4, 30],
            [[rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(10**4)], 100],
            [[rng.choice("ABC") for _ in range(10**4)], 7],
            [[rng.choice("AAAAAAAAAB") for _ in range(10**4)], 50],
            [["A"] * 5 + ["B"] * 5 + ["C"] * 2, 3],
        ],
        reference='''
class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        counts = Counter(tasks).values()
        top = max(counts)
        ties = sum(1 for c in counts if c == top)
        return max(len(tasks), (top - 1) * (n + 1) + ties)
''',
    ),
    problem(
        slug="design-twitter",
        title="Design Twitter",
        difficulty="MEDIUM",
        topics=["heap", "arrays-hashing"],
        tags=["heap", "design", "hash-map"],
        statement="""
Design a tiny social network where users post short messages and see a timeline. Implement `Twitter`:

- `Twitter()` creates the empty service.
- `postTweet(userId, tweetId)` records that `userId` posted a message with id `tweetId`. Every `tweetId` is used at most once.
- `getNewsFeed(userId)` returns the ids of the **10 most recent** messages posted by `userId` or by anyone `userId` currently follows, newest first (fewer than 10 if there are not that many).
- `follow(followerId, followeeId)` makes `followerId` follow `followeeId`.
- `unfollow(followerId, followeeId)` stops that; it does nothing if they were not following.

A user always sees their own posts and never follows themselves. "Recent" means by the order in which `postTweet` calls happen.

Tests list the operations and their arguments; the expected output lists each return value (`null` for operations that return nothing).
""",
        constraints="- `1 <= userId, followerId, followeeId <= 500`\n- `0 <= tweetId <= 10^4`, all distinct\n- `followerId != followeeId`\n- At most `3 * 10^4` calls in total.",
        hints=["Give every post a global increasing timestamp.", "Each followed user's posts are already sorted by time: merge those lists with a heap and stop after 10."],
        editorial="Store, per user, a list of `(time, tweetId)` and a set of followees. For a feed, push the newest post of each relevant user into a max-heap; pop the best, then push that user's next-older post, until 10 ids are collected. Feed cost is O(F + 10 log F) for F followees; the other operations are O(1).",
        signature=cls("Twitter", [], [
            ("postTweet", [("userId", "int"), ("tweetId", "int")], "void"),
            ("getNewsFeed", [("userId", "int")], "list<int>"),
            ("follow", [("followerId", "int"), ("followeeId", "int")], "void"),
            ("unfollow", [("followerId", "int"), ("followeeId", "int")], "void"),
        ]),
        samples=[
            ([["Twitter", "postTweet", "postTweet", "getNewsFeed", "follow", "getNewsFeed", "unfollow", "getNewsFeed"],
              [[], [7, 70], [3, 30], [7], [7, 3], [7], [7, 3], [7]]],
             "User 7 sees only post 70, then 30 and 70 (newest first) while following user 3, then 70 again."),
        ],
        hidden=_twitter_cases,
        reference='''
class Twitter:
    def __init__(self):
        self.time = 0
        self.posts = defaultdict(list)
        self.follows = defaultdict(set)

    def postTweet(self, userId: int, tweetId: int) -> None:
        self.time += 1
        self.posts[userId].append((self.time, tweetId))

    def getNewsFeed(self, userId: int) -> List[int]:
        heap = []
        for u in self.follows[userId] | {userId}:
            p = self.posts.get(u)
            if p:
                i = len(p) - 1
                heap.append((-p[i][0], p[i][1], u, i))
        heapq.heapify(heap)
        feed = []
        while heap and len(feed) < 10:
            _, tid, u, i = heapq.heappop(heap)
            feed.append(tid)
            if i > 0:
                t, nxt = self.posts[u][i - 1]
                heapq.heappush(heap, (-t, nxt, u, i - 1))
        return feed

    def follow(self, followerId: int, followeeId: int) -> None:
        if followerId != followeeId:
            self.follows[followerId].add(followeeId)

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.follows[followerId].discard(followeeId)
''',
    ),
    problem(
        slug="find-median-from-data-stream",
        title="Find Median From Data Stream",
        difficulty="HARD",
        topics=["heap"],
        tags=["heap", "design", "data-stream"],
        statement="""
The median of a list of numbers is its middle value once sorted; for an even count it is the average of the two middle values (so the median of `[1, 4, 6, 9]` is `5.0`).

Implement `MedianFinder`, which receives numbers one at a time:

- `MedianFinder()` starts with no numbers.
- `addNum(num)` adds `num`.
- `findMedian()` returns the median of all numbers added so far, as a floating-point value. It is only called when at least one number has been added.

Answers within `10^-5` of the true median are accepted. Tests list the operations and their arguments; the expected output lists each return value (`null` for operations that return nothing).
""",
        constraints="- `-10^5 <= num <= 10^5`\n- At most `5 * 10^4` calls in total.",
        hints=["Split the numbers into a lower half and an upper half.", "A max-heap for the lower half and a min-heap for the upper half expose both middle candidates."],
        editorial="Keep a max-heap `low` and a min-heap `high` with `len(low) == len(high)` or one more. Insert into `low`, move its top to `high`, and move back if `high` became larger. The median is `low`'s top, or the mean of both tops. `addNum` is O(log n), `findMedian` O(1).",
        signature=cls("MedianFinder", [], [("addNum", [("num", "int")], "void"), ("findMedian", [], "double")]),
        samples=[
            ([["MedianFinder", "addNum", "findMedian", "addNum", "findMedian", "addNum", "addNum", "findMedian"], [[], [10], [], [-2], [], [7], [3], []]],
             "Medians: 10, then (−2 + 10) / 2 = 4, then for [−2, 3, 7, 10] it is 5."),
        ],
        hidden=_median_cases,
        reference='''
class MedianFinder:
    def __init__(self):
        self.low = []
        self.high = []

    def addNum(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def findMedian(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2.0
''',
    ),
    # ---------------------------------------------------------- backtracking
    problem(
        slug="subsets",
        title="Subsets",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "bit-manipulation"],
        statement="""
Given an array `nums` of **distinct** integers, return every possible subset of it (its power set), including the empty subset and `nums` itself.

Each subset must appear exactly once. Subsets, and the values inside each subset, may be listed in any order.
""",
        constraints="- `1 <= nums.length <= 10`\n- `-10 <= nums[i] <= 10`\n- All values are distinct.",
        hints=["Each element is either taken or skipped.", "Alternatively, each integer `0 .. 2^n - 1` encodes one subset in its bits."],
        editorial="DFS over indices: at index `i`, recurse once without `nums[i]` and once with it, recording the current subset at the leaves (or at every node with a forward-only loop). There are `2^n` subsets, so the work is O(n * 2^n).",
        signature=fn("subsets", [("nums", "int[]")], "list<list<int>>"),
        checker="ANY_ORDER_NESTED",
        samples=[([[4, 7]], "Four subsets: [], [4], [7], [4, 7]."), ([[-1, 0, 5]], "Eight subsets.")],
        hidden=lambda rng: [[[9]], [[-10]], [distinct(rng, 4, -10, 10)], [distinct(rng, 7, -10, 10)], [distinct(rng, 10, -10, 10)], [list(range(-10, 0))], [list(range(10, 0, -1))], [distinct(rng, 10, -10, 10)]],
        reference='''
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        res = [[]]
        for x in nums:
            res += [s + [x] for s in res]
        return res
''',
    ),
    problem(
        slug="combination-sum",
        title="Combination Sum",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "array"],
        statement="""
You are given an array `candidates` of **distinct** positive integers and a positive integer `target`. Find every combination of candidates whose values add up to `target`. Any candidate may be used **any number of times**.

Two combinations are the same if they use each value the same number of times; list each distinct combination once. Combinations, and the values within them, may be in any order. Return an empty list if none exists.

Every test has fewer than 150 combinations.
""",
        constraints="- `1 <= candidates.length <= 30`\n- `2 <= candidates[i] <= 40`, all distinct\n- `1 <= target <= 40`",
        hints=["To avoid producing the same multiset twice, only allow choices at or after the current index.", "Sort the candidates so you can stop as soon as one is too large."],
        editorial="Sort `candidates`. DFS with `(start, remaining)`: for each index `i >= start` with `candidates[i] <= remaining`, append it and recurse with `(i, remaining - candidates[i])` (same `i`, since reuse is allowed). Record the path when `remaining == 0`. The non-decreasing index order makes every multiset appear once.",
        signature=fn("combinationSum", [("candidates", "int[]"), ("target", "int")], "list<list<int>>"),
        checker="ANY_ORDER_NESTED",
        samples=[([[3, 4, 5], 8], "3 + 5 and 4 + 4."), ([[6, 9], 4], "Every candidate exceeds 4, so nothing works.")],
        hidden=lambda rng: [
            [[2], 1],
            [[2], 40],
            [[40], 40],
            [[3, 5, 7], 2],
            _comb_sum(rng, 5, 2, 12, 20),
            _comb_sum(rng, 10, 5, 40, 40),
            _comb_sum(rng, 30, 11, 40, 40),
            _comb_sum(rng, 6, 2, 9, 30),
            _comb_sum(rng, 3, 2, 8, 40),
            [list(range(21, 41)) + list(range(13, 21)) + [7, 9], 39],
        ],
        reference='''
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        cands = sorted(candidates)
        res, path = [], []

        def dfs(start, remaining):
            if remaining == 0:
                res.append(path[:])
                return
            for i in range(start, len(cands)):
                c = cands[i]
                if c > remaining:
                    break
                path.append(c)
                dfs(i, remaining - c)
                path.pop()

        dfs(0, target)
        return res
''',
    ),
    problem(
        slug="permutations",
        title="Permutations",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "array"],
        statement="""
Given an array `nums` of **distinct** integers, return every ordering (permutation) of its elements. The permutations may be listed in any order, but each must appear exactly once.
""",
        constraints="- `1 <= nums.length <= 6`\n- `-10 <= nums[i] <= 10`\n- All values are distinct.",
        hints=["Pick the first element in every possible way, then permute the rest.", "Track which elements are already in the current arrangement."],
        editorial="Backtrack over positions: maintain a `used` flag per element; at each depth try every unused element, recurse, then undo. At depth `n` record a copy. There are `n!` results, each of length `n`, so O(n * n!).",
        signature=fn("permute", [("nums", "int[]")], "list<list<int>>"),
        checker="ANY_ORDER",
        samples=[([[5, -2, 8]], "3! = 6 orderings."), ([[4, 9]], "Two orderings.")],
        hidden=lambda rng: [[[0]], [[-10, 10]], [distinct(rng, 4, -10, 10)], [distinct(rng, 5, -10, 10)], [distinct(rng, 6, -10, 10)], [[1, 2, 3, 4, 5, 6]], [[-1, -2, -3, -4, -5, -6]]],
        reference='''
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        res, path, used = [], [], [False] * len(nums)

        def dfs():
            if len(path) == len(nums):
                res.append(path[:])
                return
            for i, x in enumerate(nums):
                if not used[i]:
                    used[i] = True
                    path.append(x)
                    dfs()
                    path.pop()
                    used[i] = False

        dfs()
        return res
''',
    ),
    problem(
        slug="subsets-ii",
        title="Subsets II",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "array"],
        statement="""
Given an integer array `nums` that **may contain duplicates**, return all distinct subsets of it.

Two subsets are the same if they contain the same values with the same multiplicities, so each such multiset must appear exactly once. Subsets, and the values inside each subset, may be listed in any order.
""",
        constraints="- `1 <= nums.length <= 10`\n- `-10 <= nums[i] <= 10`",
        hints=["Sort first so equal values are adjacent.", "At a given depth, only branch on the first of a run of equal values."],
        editorial="Sort `nums`. DFS from `start`: record the current path, then for each `i >= start` skip `nums[i]` if `i > start` and it equals `nums[i - 1]`; otherwise include it and recurse from `i + 1`. Equivalently, for a value occurring `c` times, branch on taking it `0..c` times. O(n * 2^n) worst case.",
        signature=fn("subsetsWithDup", [("nums", "int[]")], "list<list<int>>"),
        checker="ANY_ORDER_NESTED",
        samples=[([[3, 3, 1]], "Six distinct subsets: [], [1], [3], [1,3], [3,3], [1,3,3]."), ([[9, 9]], "[], [9], [9, 9].")],
        hidden=lambda rng: [[[0]], [[5] * 10], [ints(rng, 6, -2, 2)], [ints(rng, 10, -3, 3)], [ints(rng, 10, -10, 10)], [distinct(rng, 10, -10, 10)], [[1, 1, 2, 2, 3, 3, 4, 4, 5, 5]], [[-10, 10] * 5]],
        reference='''
class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        nums = sorted(nums)
        res, path = [], []

        def dfs(start):
            res.append(path[:])
            for i in range(start, len(nums)):
                if i > start and nums[i] == nums[i - 1]:
                    continue
                path.append(nums[i])
                dfs(i + 1)
                path.pop()

        dfs(0)
        return res
''',
    ),
    problem(
        slug="combination-sum-ii",
        title="Combination Sum II",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "array"],
        statement="""
You are given an array `candidates` of positive integers (values may repeat) and a positive integer `target`. Find every distinct combination of elements that sums to `target`, where each **element** of `candidates` may be used at most once.

Combinations are compared as multisets of values, and each must be listed only once. Combinations, and the values inside them, may be in any order. Return an empty list if none exists.
""",
        constraints="- `1 <= candidates.length <= 100`\n- `1 <= candidates[i] <= 50`\n- `1 <= target <= 30`",
        hints=["Sorting brings equal values together and lets you stop early.", "At one recursion level, branching on two equal values would produce duplicate combinations."],
        editorial="Sort. DFS `(start, remaining)`: for `i` from `start`, skip `i` if `i > start` and `candidates[i] == candidates[i - 1]`; stop once `candidates[i] > remaining`; otherwise take it and recurse with `(i + 1, remaining - candidates[i])`. Generating all subsets and deduplicating afterwards is far too slow for 100 elements.",
        signature=fn("combinationSum2", [("candidates", "int[]"), ("target", "int")], "list<list<int>>"),
        checker="ANY_ORDER_NESTED",
        samples=[([[3, 1, 3, 2, 4], 6], "1 + 2 + 3, 2 + 4 and 3 + 3."), ([[8, 9], 5], "No combination reaches 5.")],
        hidden=lambda rng: [
            [[1], 1],
            [[2], 1],
            [[1] * 100, 30],
            [[50] * 100, 30],
            [ints(rng, 10, 1, 10), 15],
            [ints(rng, 100, 1, 5), 30],
            [ints(rng, 100, 1, 50), 30],
            [ints(rng, 100, 1, 12), 30],
            [list(range(1, 31)), 30],
            [list(range(1, 31)) * 3 + [1] * 10, 25],
        ],
        reference='''
class Solution:
    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:
        cands = sorted(candidates)
        res, path = [], []

        def dfs(start, remaining):
            if remaining == 0:
                res.append(path[:])
                return
            for i in range(start, len(cands)):
                c = cands[i]
                if c > remaining:
                    break
                if i > start and c == cands[i - 1]:
                    continue
                path.append(c)
                dfs(i + 1, remaining - c)
                path.pop()

        dfs(0, target)
        return res
''',
    ),
    problem(
        slug="word-search",
        title="Word Search",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "matrix", "dfs"],
        statement="""
Given an `m x n` grid of letters `board` and a string `word`, decide whether `word` can be traced in the grid.

A trace starts at any cell and moves to a horizontally or vertically adjacent cell for each next letter. A single cell may be used **at most once** in the same trace. Letters are case-sensitive.
""",
        constraints="- `1 <= m, n <= 6`\n- `1 <= word.length <= 15`\n- `board` and `word` contain only English letters (upper and lower case).",
        hints=["Start a depth-first search from every cell that matches the first letter.", "Mark a cell as visited while it is on the current path and unmark it when backtracking."],
        editorial="For each cell run a DFS that matches `word[i]` at the current cell, temporarily overwrites the cell with a marker, explores the four neighbours for `word[i + 1]`, then restores the cell. Useful pruning: return early if the board does not contain enough copies of some letter, and search the reversed word if its last letter is rarer than its first. Worst case O(m * n * 3^L).",
        signature=fn("exist", [("board", "char[][]"), ("word", "string")], "boolean"),
        samples=[
            ([[["C", "A", "T"], ["O", "R", "S"], ["D", "E", "Q"]], "CARE"], "C, A, R, E goes right, down, down."),
            ([[["C", "A", "T"], ["O", "R", "S"], ["D", "E", "Q"]], "TAT"], "The single T cannot be used twice."),
        ],
        hidden=_word_search_cases,
        reference='''
class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        m, n = len(board), len(board[0])
        if len(word) > m * n:
            return False
        have = Counter(c for row in board for c in row)
        need = Counter(word)
        if any(have[c] < k for c, k in need.items()):
            return False
        if have[word[0]] > have[word[-1]]:
            word = word[::-1]

        def dfs(r, c, i):
            if board[r][c] != word[i]:
                return False
            if i == len(word) - 1:
                return True
            board[r][c] = "#"
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and dfs(nr, nc, i + 1):
                    board[r][c] = word[i]
                    return True
            board[r][c] = word[i]
            return False

        return any(dfs(r, c, 0) for r in range(m) for c in range(n))
''',
    ),
    problem(
        slug="palindrome-partitioning",
        title="Palindrome Partitioning",
        difficulty="MEDIUM",
        topics=["backtracking", "dynamic-programming"],
        tags=["backtracking", "string", "dynamic-programming"],
        statement="""
Given a string `s`, split it into consecutive non-empty pieces so that **every** piece reads the same forwards and backwards. Return all such splits.

Each split is a list of the pieces in their original left-to-right order. The splits themselves may be listed in any order.
""",
        constraints="- `1 <= s.length <= 16`\n- `s` contains only lowercase English letters.",
        hints=["Choose the first piece (it must be a palindrome), then split the rest recursively.", "Precompute which substrings `s[i..j]` are palindromes."],
        editorial="Build a table `pal[i][j]` (palindrome iff `s[i] == s[j]` and `pal[i+1][j-1]`). DFS from `start`: for every `end` with `pal[start][end]`, append `s[start..end]` and recurse from `end + 1`; record the path when `start == len(s)`. Output size is up to `2^(n-1)` splits.",
        signature=fn("partition", [("s", "string")], "list<list<string>>"),
        checker="ANY_ORDER",
        samples=[(["noon"], "[n,o,o,n], [n,oo,n] and [noon]."), (["xyz"], "Only single letters work.")],
        hidden=lambda rng: [
            ["q"],
            ["ab"],
            ["aaaaaaaaaaaaaa"],
            ["abababababababab"],
            ["racecarannakayak"],
            ["".join(rng.choice("ab") for _ in range(16))],
            ["".join(rng.choice("abc") for _ in range(16))],
            ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(16))],
            ["aabbaabbaabbaabb"],
        ],
        reference='''
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                pal[i][j] = s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1])
        res, path = [], []

        def dfs(start):
            if start == n:
                res.append(path[:])
                return
            for end in range(start, n):
                if pal[start][end]:
                    path.append(s[start:end + 1])
                    dfs(end + 1)
                    path.pop()

        dfs(0)
        return res
''',
    ),
    problem(
        slug="letter-combinations-of-a-phone-number",
        title="Letter Combinations of a Phone Number",
        difficulty="MEDIUM",
        topics=["backtracking"],
        tags=["backtracking", "string", "hash-map"],
        statement="""
On a classic phone keypad the digits map to letters as follows:

| digit | letters | digit | letters |
|---|---|---|---|
| 2 | abc | 6 | mno |
| 3 | def | 7 | pqrs |
| 4 | ghi | 8 | tuv |
| 5 | jkl | 9 | wxyz |

Given a string `digits` made of the characters `2`–`9`, return every string that can be typed by choosing one letter for each digit, in order. Return an empty list when `digits` is empty. The strings may be listed in any order.
""",
        constraints="- `0 <= digits.length <= 4`\n- Each character of `digits` is in `'2'..'9'`.",
        hints=["Build the answer one digit at a time, extending every partial string with each possible letter."],
        editorial="Start with `[\"\"]` (or nothing for empty input) and, for each digit, replace the list by every partial string extended with each of that digit's letters. Equivalent to a DFS over positions. At most `4^n` results of length `n`.",
        signature=fn("letterCombinations", [("digits", "string")], "list<string>"),
        checker="ANY_ORDER",
        samples=[(["58"], "3 x 3 = 9 strings: jt, ju, jv, kt, ..."), (["9"], "w, x, y, z.")],
        hidden=lambda rng: [[""], ["2"], ["7"], ["22"], ["79"], ["234"], ["9999"], ["7979"], ["".join(rng.choice("23456789") for _ in range(4))], ["2345"]],
        reference='''
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        res = [""]
        for d in digits:
            res = [p + c for p in res for c in keys[d]]
        return res
''',
    ),
    problem(
        slug="n-queens",
        title="N Queens",
        difficulty="HARD",
        topics=["backtracking"],
        tags=["backtracking", "matrix"],
        statement="""
Place `n` chess queens on an `n x n` board so that no two of them share a row, a column or a diagonal. Return **all** such placements.

Describe each placement as a list of `n` strings, one per row from top to bottom, where `'Q'` marks a queen and `'.'` an empty square. The placements may be listed in any order (each one exactly once); return an empty list if there are none.
""",
        constraints="- `1 <= n <= 9`",
        hints=["Exactly one queen goes in each row, so decide the rows in order.", "Keep sets of used columns, `row - col` diagonals and `row + col` anti-diagonals for O(1) conflict checks."],
        editorial="Backtrack row by row. For row `r`, try each column `c` not in `cols`, `r - c` not in `diag`, `r + c` not in `anti`; mark, recurse to `r + 1`, unmark. When `r == n`, render the board. The search is bounded by `n!` and is fast for `n <= 9` (352 solutions).",
        signature=fn("solveNQueens", [("n", "int")], "list<list<string>>"),
        checker="ANY_ORDER",
        samples=[([5], "There are 10 placements on a 5 x 5 board."), ([2], "No placement exists on a 2 x 2 board.")],
        hidden=lambda rng: [[1], [3], [4], [6], [7], [8], [9]],
        reference='''
class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        res, queens = [], []
        cols, diag, anti = set(), set(), set()

        def dfs(r):
            if r == n:
                res.append(["." * c + "Q" + "." * (n - c - 1) for c in queens])
                return
            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue
                cols.add(c); diag.add(r - c); anti.add(r + c); queens.append(c)
                dfs(r + 1)
                cols.remove(c); diag.remove(r - c); anti.remove(r + c); queens.pop()

        dfs(0)
        return res
''',
    ),
    # ------------------------------------------------------------- intervals
    problem(
        slug="insert-interval",
        title="Insert Interval",
        difficulty="MEDIUM",
        topics=["intervals"],
        tags=["intervals", "array"],
        statement="""
You are given a list of closed intervals `intervals[i] = [start_i, end_i]` that do not overlap or touch one another and are sorted by `start_i`, plus one more interval `newInterval = [start, end]`.

Add `newInterval` to the list, merging it with every interval it overlaps or touches (sharing an endpoint counts), and return the resulting list. It must again be sorted by start and contain no overlapping intervals.

You may build a new list rather than modifying the input.
""",
        constraints="- `0 <= intervals.length <= 10^4`\n- `0 <= start_i <= end_i <= 10^5`\n- `intervals` is sorted by `start_i` and its intervals are pairwise disjoint.\n- `0 <= start <= end <= 10^5`",
        hints=["Three phases: intervals completely before the new one, intervals that overlap it, intervals completely after it."],
        editorial="Copy intervals with `end < newStart`. While the next interval has `start <= newEnd`, widen the new interval to cover it. Append the merged interval, then the rest. One pass, O(n).",
        signature=fn("insert", [("intervals", "int[][]"), ("newInterval", "int[]")], "int[][]"),
        samples=[([[[1, 3], [5, 7], [9, 12]], [6, 10]], "[6,10] swallows [5,7] and [9,12] into [5,12]."), ([[[2, 4]], [7, 8]], "No overlap: the new interval goes after.")],
        hidden=_insert_cases,
        reference='''
class Solution:
    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        s, e = newInterval
        res, i, n = [], 0, len(intervals)
        while i < n and intervals[i][1] < s:
            res.append(intervals[i]); i += 1
        while i < n and intervals[i][0] <= e:
            s = min(s, intervals[i][0]); e = max(e, intervals[i][1]); i += 1
        res.append([s, e])
        res.extend(intervals[i:])
        return res
''',
    ),
    problem(
        slug="merge-intervals",
        title="Merge Intervals",
        difficulty="MEDIUM",
        topics=["intervals"],
        tags=["intervals", "sorting"],
        statement="""
Given a list of closed intervals `intervals[i] = [start_i, end_i]` in no particular order, combine every group of overlapping intervals into one interval and return the resulting non-overlapping intervals.

Intervals that merely touch (one ends exactly where another starts) also merge. The result may be listed in any order.
""",
        constraints="- `1 <= intervals.length <= 10^4`\n- `0 <= start_i <= end_i <= 10^4`",
        hints=["After sorting by start, any interval can only overlap the group directly before it."],
        editorial="Sort by start. Walk through: if an interval starts at or before the end of the last merged interval, extend that end; otherwise start a new merged interval. O(n log n).",
        signature=fn("merge", [("intervals", "int[][]")], "int[][]"),
        checker="ANY_ORDER",
        samples=[([[[8, 10], [1, 4], [2, 6], [15, 15]]], "[1,4] and [2,6] combine into [1,6]."), ([[[3, 5], [5, 9]]], "Touching intervals merge.")],
        hidden=_merge_cases,
        reference='''
class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        res = []
        for s, e in sorted(intervals):
            if res and s <= res[-1][1]:
                if e > res[-1][1]:
                    res[-1][1] = e
            else:
                res.append([s, e])
        return res
''',
    ),
    problem(
        slug="non-overlapping-intervals",
        title="Non Overlapping Intervals",
        difficulty="MEDIUM",
        topics=["intervals", "greedy"],
        tags=["intervals", "greedy", "sorting"],
        statement="""
Given intervals `intervals[i] = [start_i, end_i]`, return the smallest number of intervals you must delete so that no two of the remaining intervals overlap.

Two intervals that only share an endpoint, such as `[2, 5]` and `[5, 7]`, do **not** overlap.
""",
        constraints="- `1 <= intervals.length <= 10^5`\n- `-5 * 10^4 <= start_i < end_i <= 5 * 10^4`",
        hints=["Equivalently, keep as many pairwise non-overlapping intervals as possible.", "Among intervals that could come next, the one that ends earliest leaves the most room."],
        editorial="Sort by end. Greedily keep an interval whenever its start is at least the end of the last kept one, otherwise delete it. The deletions counted are the answer. O(n log n).",
        signature=fn("eraseOverlapIntervals", [("intervals", "int[][]")], "int"),
        samples=[([[[1, 5], [2, 3], [4, 6], [6, 9]]], "Removing [1,5] leaves [2,3], [4,6], [6,9]."), ([[[0, 4], [0, 4], [0, 4]]], "Only one copy can stay.")],
        hidden=lambda rng: [
            [[[-50000, 50000]]],
            [[[1, 2], [2, 3], [3, 4]]],
            [[[0, 10], [1, 2], [3, 4], [5, 6], [7, 8]]],
            [[[-3, 7]] * 100],
            [_overlap_rand(rng, 10, -10, 10, 5)],
            [_overlap_rand(rng, 1000, -5 * 10**4, 5 * 10**4, 200)],
            [_overlap_rand(rng, 2 * 10**4, -5 * 10**4, 5 * 10**4, 10)],
            [_overlap_rand(rng, 10**5, -5 * 10**4, 5 * 10**4, 1000)],
            [[[i, i + 1] for i in range(-5 * 10**4, 5 * 10**4, 20)]],
        ],
        reference='''
class Solution:
    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        intervals.sort(key=lambda x: x[1])
        removed, end = 0, -10**18
        for s, e in intervals:
            if s >= end:
                end = e
            else:
                removed += 1
        return removed
''',
    ),
    problem(
        slug="meeting-rooms",
        title="Meeting Rooms",
        difficulty="EASY",
        topics=["intervals"],
        tags=["intervals", "sorting"],
        statement="""
Each meeting is given as `intervals[i] = [start_i, end_i]` and occupies the half-open time range `[start_i, end_i)`: a meeting ending at time `t` does not clash with one starting at `t`.

Return `true` if a single person could attend every meeting (no two meetings overlap), otherwise `false`.
""",
        constraints="- `0 <= intervals.length <= 10^4`\n- `0 <= start_i < end_i <= 10^6`",
        hints=["Sort the meetings by start time; only neighbours in that order need to be compared."],
        editorial="Sort by start and check that every meeting starts no earlier than the previous one ends. O(n log n).",
        signature=fn("canAttendMeetings", [("intervals", "int[][]")], "boolean"),
        samples=[([[[9, 12], [1, 4], [4, 9]]], "Back-to-back meetings are fine."), ([[[2, 6], [5, 8]]], "These overlap during [5, 6).")],
        hidden=lambda rng: [
            [[]],
            [[[0, 10**6]]],
            [[[5, 10], [5, 10]]],
            [[[i * 100, i * 100 + 100] for i in range(10**4)][::-1]],
            [[[i * 100, i * 100 + 101] for i in range(10**4)]],
            [sorted([[i * 100, i * 100 + 50] for i in range(10**4)], key=lambda _: rng.random())],
            [_meeting_rand(rng, 10, 5, 100)],
            [_meeting_rand(rng, 10**4, 1000)],
            [[[i * 50, i * 50 + 49] for i in range(9999)] + [[123456, 123460]]],
        ],
        reference='''
class Solution:
    def canAttendMeetings(self, intervals: List[List[int]]) -> bool:
        intervals = sorted(intervals)
        return all(intervals[i - 1][1] <= intervals[i][0] for i in range(1, len(intervals)))
''',
    ),
    problem(
        slug="meeting-rooms-ii",
        title="Meeting Rooms II",
        difficulty="MEDIUM",
        topics=["intervals", "heap"],
        tags=["intervals", "heap", "sorting", "sweep-line"],
        statement="""
Each meeting is given as `intervals[i] = [start_i, end_i]` and occupies the half-open time range `[start_i, end_i)`, so a room freed at time `t` can host a meeting starting at `t`.

Return the minimum number of rooms needed so that every meeting can take place.
""",
        constraints="- `1 <= intervals.length <= 10^4`\n- `0 <= start_i < end_i <= 10^6`",
        hints=["The answer is the largest number of meetings running at the same moment.", "Sort start times and end times separately and sweep."],
        editorial="Sort meetings by start and keep a min-heap of end times of rooms in use; for each meeting, free the earliest-ending room if it ends by the new start, then push the new end. The heap's maximum size is the answer. A two-pointer sweep over sorted starts and ends works too. O(n log n).",
        signature=fn("minMeetingRooms", [("intervals", "int[][]")], "int"),
        samples=[([[[1, 5], [2, 3], [3, 8], [6, 7]]], "At time 2 two meetings run, and again at times 3 and 6; never three."), ([[[4, 6], [6, 9]]], "The second meeting reuses the first room.")],
        hidden=lambda rng: [
            [[[0, 1]]],
            [[[3, 9]] * 50],
            [[[i, i + 1] for i in range(10**4)]],
            [[[0, 10**6 - i] for i in range(10**4)]],
            [_meeting_rand(rng, 10, 5, 30)],
            [_meeting_rand(rng, 1000, 5000)],
            [_meeting_rand(rng, 10**4, 1000)],
            [_meeting_rand(rng, 10**4, 200000)],
            [[[i, 10**6] for i in range(0, 20000, 2)]],
        ],
        reference='''
class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        starts = sorted(s for s, _ in intervals)
        ends = sorted(e for _, e in intervals)
        rooms = best = j = 0
        for s in starts:
            while ends[j] <= s:
                j += 1
                rooms -= 1
            rooms += 1
            best = max(best, rooms)
        return best
''',
    ),
    problem(
        slug="minimum-interval-to-include-each-query",
        title="Minimum Interval to Include Each Query",
        difficulty="HARD",
        topics=["intervals", "heap"],
        tags=["intervals", "heap", "sorting", "offline-queries"],
        statement="""
You are given closed intervals `intervals[i] = [left_i, right_i]`; the size of an interval is `right_i - left_i + 1` (the number of integers it covers). You are also given an array `queries`.

For every query value `q`, find the smallest size among intervals with `left_i <= q <= right_i`, or `-1` if no interval contains `q`. Return the answers in the same order as `queries`.
""",
        constraints="- `1 <= intervals.length <= 5 * 10^4`\n- `1 <= queries.length <= 5 * 10^4`\n- `1 <= left_i <= right_i <= 10^7`\n- `1 <= queries[j] <= 10^7`",
        hints=["Answering the queries in increasing order lets you add intervals as their left end is reached.", "Keep candidate intervals in a min-heap by size and lazily discard those whose right end is behind the query."],
        editorial="Sort intervals by left end and process queries in increasing order (remembering their original positions). Before answering `q`, push every interval with `left <= q` as `(size, right)`; then pop from the heap while its top has `right < q`. The top's size is the answer, or `-1` if empty. O((n + q) log n).",
        signature=fn("minInterval", [("intervals", "int[][]"), ("queries", "int[]")], "int[]"),
        samples=[([[[2, 6], [4, 5], [9, 9]], [5, 1, 9, 7]], "5 is inside [4,5] (size 2); 1 is in nothing; 9 is in [9,9]; 7 is in nothing."), ([[[1, 10], [3, 3]], [3, 4]], "3 fits the size-1 interval; 4 only fits [1,10].")],
        hidden=_min_interval_cases,
        reference='''
class Solution:
    def minInterval(self, intervals: List[List[int]], queries: List[int]) -> List[int]:
        intervals = sorted(intervals)
        res = [-1] * len(queries)
        heap, i, n = [], 0, len(intervals)
        for q, qi in sorted((q, i) for i, q in enumerate(queries)):
            while i < n and intervals[i][0] <= q:
                l, r = intervals[i]
                heapq.heappush(heap, (r - l + 1, r))
                i += 1
            while heap and heap[0][1] < q:
                heapq.heappop(heap)
            if heap:
                res[qi] = heap[0][0]
        return res
''',
    ),
]
