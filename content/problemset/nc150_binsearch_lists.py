"""
NeetCode 150: Binary Search and Linked List problems.

Statements are original CodeForge writing; the problems themselves are the
well-known tasks listed in the NeetCode 150 (metadata: content/vendor, MIT).
"""
from cf import problem, fn, cls, ints, distinct


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def _binary_search_cases(rng):
    cases = [[[5], 5], [[5], -3], [[-9999, 9999], 9999], [[-9999, 9999], 0]]
    for n in [10, 1000, 10000]:
        nums = sorted(distinct(rng, n, -9999, 9999))
        cases.append([nums, rng.choice(nums)])
        missing = rng.randint(-9999, 9999)
        while missing in set(nums):
            missing = rng.randint(-9999, 9999)
        cases.append([nums, missing])
    big = sorted(distinct(rng, 10000, -9999, 9999))
    cases.append([big, big[0]])
    cases.append([big, big[-1]])
    return cases


def _matrix(rng, m, n):
    vals = sorted(distinct(rng, m * n, -10000, 10000))
    return [vals[r * n:(r + 1) * n] for r in range(m)]


def _matrix_cases(rng):
    cases = [[[[7]], 7], [[[7]], 8], [[[1, 3, 5, 7]], 4], [[[1], [3], [5], [7]], 5]]
    for m, n in [(5, 8), (100, 100), (37, 61)]:
        mat = _matrix(rng, m, n)
        flat = [x for row in mat for x in row]
        present = set(flat)
        cases.append([mat, rng.choice(flat)])
        t = rng.randint(-10000, 10000)
        while t in present:
            t = rng.randint(-10000, 10000)
        cases.append([mat, t])
    mat = _matrix(rng, 100, 100)
    cases.append([mat, mat[-1][-1]])
    cases.append([mat, mat[0][0] - 1 if mat[0][0] > -10000 else mat[-1][-1] + 1])
    return cases


def _koko_cases(rng):
    cases = [[[1], 1], [[10**9], 1], [[10**9], 10**9], [[3, 3, 3], 3]]
    for n in [10, 1000, 10000]:
        piles = ints(rng, n, 1, 10**9)
        cases.append([piles, rng.randint(n, 2 * n)])
        cases.append([piles, rng.randint(n, 10**9)])
    cases.append([[10**9] * 10000, 10000])
    cases.append([ints(rng, 10000, 1, 10**9), 10**9])
    return cases


def _rotated(rng, n, lo, hi):
    nums = sorted(distinct(rng, n, lo, hi))
    k = rng.randint(0, n - 1)
    return nums[k:] + nums[:k]


def _find_min_cases(rng):
    cases = [[[42]], [[2, 1]], [[1, 2]], [list(range(-5000, 0))], [list(range(1, 5000)) + [-5000]]]
    for n in [7, 100, 5000, 5000]:
        cases.append([_rotated(rng, n, -5000, 5000)])
    return cases


def _search_rot_cases(rng):
    cases = [[[1], 1], [[1], 0], [[3, 1], 1], [[3, 1], 2]]
    for n in [10, 500, 5000]:
        nums = _rotated(rng, n, -10000, 10000)
        cases.append([nums, rng.choice(nums)])
        present = set(nums)
        t = rng.randint(-10000, 10000)
        while t in present:
            t = rng.randint(-10000, 10000)
        cases.append([nums, t])
    nums = list(range(0, 5000))
    cases.append([nums, 4999])
    return cases


def _timemap_ops(rng, n_ops, n_keys, get_ratio=0.5):
    ops, args = ["TimeMap"], [[]]
    keys = ["k%d" % i for i in range(n_keys)]
    history = {}
    t = 0
    for _ in range(n_ops):
        if rng.random() < get_ratio and t > 0:
            key = rng.choice(keys) if rng.random() < 0.9 else "zz%d" % rng.randint(0, 9)
            r = rng.random()
            if key in history and r < 0.3:
                ts = rng.choice(history[key])  # exact timestamp of a set
            elif key in history and r < 0.45:
                ts = max(1, history[key][0] - rng.randint(0, 3))  # before or at the first set
            else:
                ts = rng.randint(1, min(10**7, t + 1000))
            ops.append("get")
            args.append([key, ts])
        else:
            t += rng.randint(1, 50)
            key = rng.choice(keys)
            history.setdefault(key, []).append(t)
            ops.append("set")
            args.append([key, "v%d" % rng.randint(0, 999), t])
    return [ops, args]


def _median_cases(rng):
    cases = [[[], [1]], [[2], []], [[1, 1, 1], [1, 1]], [[-5, 3], [-5, 3]], [[1, 2], [3, 4, 5, 6, 7, 8]]]
    for m, n in [(0, 1000), (1000, 1), (999, 1000), (1000, 1000), (17, 400)]:
        a = sorted(ints(rng, m, -10**6, 10**6))
        b = sorted(ints(rng, n, -10**6, 10**6))
        cases.append([a, b])
    cases.append([list(range(-1000000, -999000)), list(range(999000, 1000000))])
    return cases


def _sorted_list(rng, n, lo, hi):
    return sorted(ints(rng, n, lo, hi))


def _merge_two_cases(rng):
    cases = [[[], [0]], [[-100], []], [[5, 5, 5], [5, 5]], [[1, 2, 3], [4, 5, 6]]]
    for a, b in [(10, 10), (50, 50), (50, 1), (0, 50), (30, 45)]:
        cases.append([_sorted_list(rng, a, -100, 100), _sorted_list(rng, b, -100, 100)])
    return cases


def _remove_nth_cases(rng):
    cases = [[[9], 1], [[1, 2], 1], [[1, 2], 2]]
    for sz in [5, 30, 30, 30]:
        vals = ints(rng, sz, 0, 100)
        cases.append([vals, rng.randint(1, sz)])
    cases.append([ints(rng, 30, 0, 100), 30])
    cases.append([ints(rng, 30, 0, 100), 1])
    return cases


def _number(rng, n):
    if n == 1:
        return [rng.randint(0, 9)]
    return ints(rng, n - 1, 0, 9) + [rng.randint(1, 9)]


def _add_two_cases(rng):
    cases = [[[0], [0]], [[9] * 100, [1]], [[5], [5]], [[9] * 100, [9] * 100], [[0], [1, 2, 3]]]
    for a, b in [(1, 100), (50, 50), (100, 100), (37, 64)]:
        cases.append([_number(rng, a), _number(rng, b)])
    return cases


def _dup(rng, n, copies):
    d = rng.randint(1, n)
    others = [x for x in rng.sample(range(1, n + 1), n) if x != d][: n + 1 - copies]
    nums = others + [d] * copies
    rng.shuffle(nums)
    return [nums]


def _dup_cases(rng):
    cases = [[[1, 1]], [[2, 2, 2]], [[1, 3, 2, 2]]]
    cases += [_dup(rng, 10, 2), _dup(rng, 1000, 500), _dup(rng, 100000, 2), _dup(rng, 100000, 50000), _dup(rng, 100000, 100001)]
    nums = list(range(1, 100001)) + [100000]
    cases.append([nums])
    nums = [1] + list(range(1, 100001))
    cases.append([nums])
    return cases


def _lru_ops(rng, n_ops, capacity, key_space, get_ratio=0.5):
    ops, args = ["LRUCache"], [[capacity]]
    recent = []
    for _ in range(n_ops):
        if rng.random() < get_ratio:
            if recent and rng.random() < 0.6:
                key = rng.choice(recent[-2 * capacity - 2:])  # often around the eviction boundary
            else:
                key = rng.randint(0, key_space)
            ops.append("get")
            args.append([key])
        else:
            key = rng.randint(0, key_space) if not recent or rng.random() < 0.7 else rng.choice(recent[-capacity - 1:])
            recent.append(key)
            ops.append("put")
            args.append([key, rng.randint(0, 10**5)])
    return [ops, args]


def _merge_k_cases(rng):
    cases = [[[]], [[[]]], [[[], []]], [[[-3], [], [-3, 0]]]]
    cases.append([[_sorted_list(rng, rng.randint(0, 5), -10, 10) for _ in range(8)]])
    cases.append([[[rng.randint(-10000, 10000)] for _ in range(10000)]])
    cases.append([[_sorted_list(rng, 500, -10000, 10000) for _ in range(20)]])
    cases.append([[_sorted_list(rng, rng.randint(0, 36), -10000, 10000) for _ in range(500)]])
    cases.append([[_sorted_list(rng, 1, 7, 7) for _ in range(5000)] + [[] for _ in range(5000)]])
    cases.append([[_sorted_list(rng, 500, -10000, 10000)]])
    return cases


def _rev_k_cases(rng):
    cases = [[[1], 1], [[1, 2], 2], [[1, 2, 3], 2], [list(range(1, 11)), 10]]
    for n, k in [(5000, 1), (5000, 2), (5000, 3), (5000, 5000), (4999, 100), (100, 7)]:
        cases.append([ints(rng, n, 0, 1000), k])
    return cases


# ---------------------------------------------------------------------------
# Problems
# ---------------------------------------------------------------------------
PROBLEMS = [
    problem(
        slug="binary-search",
        title="Binary Search",
        difficulty="EASY",
        topics=["binary-search"],
        tags=["binary-search", "array"],
        statement="""
You receive an array `nums` of distinct integers sorted in strictly increasing order, plus an integer `target`.

Return the index at which `target` appears in `nums`, or `-1` if it does not appear. Aim for an algorithm that inspects only O(log n) elements.
""",
        constraints="- `1 <= nums.length <= 10^4`\n- `-10^4 < nums[i], target < 10^4`\n- All values in `nums` are distinct and sorted in ascending order.",
        hints=["Compare `target` against the middle element: one half of the array can be discarded every step.",
               "Keep an inclusive range `[lo, hi]` and stop when it becomes empty."],
        editorial="Maintain `lo = 0, hi = n - 1`. While `lo <= hi`, look at `mid = (lo + hi) // 2`: return it on a match, otherwise move `lo` past `mid` when the middle value is too small, or `hi` before it when it is too large. Each step halves the range, so the search takes O(log n) time and O(1) space.",
        signature=fn("search", [("nums", "int[]"), ("target", "int")], "int"),
        samples=[([[-8, -2, 4, 6, 15, 21], 6], "6 sits at index 3."), ([[-8, -2, 4, 6, 15, 21], 5], "5 is not in the array.")],
        hidden=_binary_search_cases,
        reference='''
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
''',
    ),
    problem(
        slug="search-a-2d-matrix",
        title="Search a 2D Matrix",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search", "matrix"],
        statement="""
An `m x n` integer grid `matrix` has two ordering properties:

- each row is sorted from left to right in non-decreasing order, and
- the first value of every row is larger than the last value of the row above it.

Given an integer `target`, return `true` if it occurs somewhere in the grid and `false` otherwise. Your solution should run in O(log(m * n)) time.
""",
        constraints="- `1 <= m, n <= 100`\n- `-10^4 <= matrix[i][j], target <= 10^4`",
        hints=["Read the grid row after row: what kind of sequence do you get?",
               "Treat position `k` of that sequence as cell `(k // n, k % n)` and binary search over `0 .. m*n - 1`."],
        editorial="Because each row starts above the previous row's end, concatenating rows yields one sorted array of length `m * n`. Binary search over virtual indices, mapping index `k` to `matrix[k // n][k % n]`. O(log(m n)) time, O(1) space. Alternatively, binary search the rows first, then within the chosen row.",
        signature=fn("searchMatrix", [("matrix", "int[][]"), ("target", "int")], "boolean"),
        samples=[([[[2, 4, 9], [12, 13, 20], [25, 31, 40]], 13], "13 is in the middle row."),
                 ([[[2, 4, 9], [12, 13, 20], [25, 31, 40]], 10], "10 would fall between rows 0 and 1, but it is not there.")],
        hidden=_matrix_cases,
        reference='''
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        m, n = len(matrix), len(matrix[0])
        lo, hi = 0, m * n - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            v = matrix[mid // n][mid % n]
            if v == target:
                return True
            if v < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
''',
    ),
    problem(
        slug="koko-eating-bananas",
        title="Koko Eating Bananas",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search", "array"],
        statement="""
There are several piles of bananas; pile `i` holds `piles[i]` bananas. A monkey picks a fixed eating speed `k` (bananas per hour, a positive integer). Every hour it chooses one non-empty pile and eats `k` bananas from it — or the whole pile if fewer than `k` remain, in which case it waits out the rest of that hour.

Given `h`, the number of hours available, return the **smallest** speed `k` that lets the monkey finish every pile within `h` hours.
""",
        constraints="- `1 <= piles.length <= 10^4`\n- `piles.length <= h <= 10^9`\n- `1 <= piles[i] <= 10^9`",
        hints=["For a fixed speed `k`, the hours needed are the sum of `ceil(pile / k)`. That total only shrinks as `k` grows.",
               "Binary search `k` between 1 and the largest pile."],
        editorial="Hours needed is a non-increasing function of `k`, and `k = max(piles)` always works since each pile then takes one hour. Binary search for the smallest `k` in `[1, max(piles)]` whose total `sum(ceil(p / k))` is at most `h`. O(n log M) time where M is the largest pile.",
        signature=fn("minEatingSpeed", [("piles", "int[]"), ("h", "int")], "int"),
        samples=[([[4, 11, 20, 6], 8], "Speed 6 needs 1 + 2 + 4 + 1 = 8 hours; speed 5 would need 10."),
                 ([[30, 12], 2], "With one hour per pile the speed must be the largest pile.")],
        hidden=_koko_cases,
        reference='''
class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        lo, hi = 1, max(piles)
        while lo < hi:
            k = (lo + hi) // 2
            if sum((p + k - 1) // k for p in piles) <= h:
                hi = k
            else:
                lo = k + 1
        return lo
''',
    ),
    problem(
        slug="find-minimum-in-rotated-sorted-array",
        title="Find Minimum in Rotated Sorted Array",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search", "array"],
        statement="""
An array of distinct integers was sorted in ascending order and then rotated some number of times (between `1` and `n`). One rotation moves the last element to the front, so rotating `[1, 2, 3, 4]` twice gives `[3, 4, 1, 2]`; rotating it `n` times gives the original order back.

Given the rotated array `nums`, return its smallest element in O(log n) time.
""",
        constraints="- `n == nums.length`\n- `1 <= n <= 5000`\n- `-5000 <= nums[i] <= 5000`\n- All values are distinct, and `nums` is a rotation of a sorted array.",
        hints=["Compare the middle element with the last element of the current range.",
               "If the middle is larger than the last element, the drop (and the minimum) is strictly to its right."],
        editorial="Keep `lo, hi`. While `lo < hi`, let `mid` be the midpoint: if `nums[mid] > nums[hi]` the minimum lies in `(mid, hi]`, so `lo = mid + 1`; otherwise it lies in `[lo, mid]`, so `hi = mid`. When the range closes, `nums[lo]` is the minimum. O(log n).",
        signature=fn("findMin", [("nums", "int[]")], "int"),
        samples=[([[8, 11, 15, -2, 0, 3]], "The values wrap around after 15; the smallest is -2."), ([[6, 7, 9]], "Rotated all the way back to sorted order.")],
        hidden=_find_min_cases,
        reference='''
class Solution:
    def findMin(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        return nums[lo]
''',
    ),
    problem(
        slug="search-in-rotated-sorted-array",
        title="Search in Rotated Sorted Array",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search", "array"],
        statement="""
`nums` contains distinct integers that were sorted ascending and then possibly cut at some position, with the two pieces swapped (for example `[10, 20, 30, 40, 50]` might become `[40, 50, 10, 20, 30]`).

Given `nums` and an integer `target`, return the index of `target` in `nums`, or `-1` if it is absent. The intended solution runs in O(log n) time.
""",
        constraints="- `1 <= nums.length <= 5000`\n- `-10^4 <= nums[i], target <= 10^4`\n- All values are distinct.\n- `nums` is an ascending array that may have been rotated.",
        hints=["At any midpoint, at least one of the two halves `[lo, mid]` or `[mid, hi]` is sorted normally.",
               "Check whether the target falls inside the range of the sorted half; if so search there, otherwise search the other half."],
        editorial="Standard binary search with an extra decision: if `nums[lo] <= nums[mid]`, the left half is sorted, so go left exactly when `nums[lo] <= target < nums[mid]`. Otherwise the right half is sorted, so go right exactly when `nums[mid] < target <= nums[hi]`. O(log n) time, O(1) space.",
        signature=fn("search", [("nums", "int[]"), ("target", "int")], "int"),
        samples=[([[40, 50, 10, 20, 30], 20], "20 is at index 3."), ([[40, 50, 10, 20, 30], 35], "35 is not present."), ([[7], 7], "A single element.")],
        hidden=_search_rot_cases,
        reference='''
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return -1
''',
    ),
    problem(
        slug="time-based-key-value-store",
        title="Time Based Key Value Store",
        difficulty="MEDIUM",
        topics=["binary-search", "arrays-hashing"],
        tags=["binary-search", "hash-map", "design"],
        statement="""
Build a key-value store that remembers every version of a key, each stamped with a time. Implement `TimeMap`:

- `TimeMap()` creates an empty store.
- `set(key, value, timestamp)` records that `key` had `value` at time `timestamp`.
- `get(key, timestamp)` returns the value recorded for `key` with the **largest timestamp not exceeding** `timestamp`. If `key` has no record at or before that time (or was never set), return the empty string `""`.

The timestamps passed to `set` strictly increase from one call to the next.

Tests list the operations and their arguments; the expected output lists each operation's return value (`null` for operations that return nothing).
""",
        constraints="- `1 <= key.length, value.length <= 100`; keys and values consist of lowercase letters and digits.\n- `1 <= timestamp <= 10^7`\n- `set` timestamps are strictly increasing.\n- At most `2 * 10^4` calls in total.",
        hints=["Since `set` timestamps only grow, each key's history is already sorted by time if you append to a list.",
               "For `get`, binary search that list for the last timestamp `<= timestamp`."],
        editorial="Keep a hash map from key to a list of `(timestamp, value)` pairs. `set` appends (the list stays sorted because timestamps increase). `get` uses `bisect_right` on the timestamps to find the last entry not after the query time, returning `\"\"` if there is none. `set` is O(1), `get` is O(log n).",
        signature=cls("TimeMap", [], [("set", [("key", "string"), ("value", "string"), ("timestamp", "int")], "void"),
                                      ("get", [("key", "string"), ("timestamp", "int")], "string")]),
        samples=[
            ([["TimeMap", "set", "get", "get", "set", "get", "get", "get"],
              [[], ["color", "red", 3], ["color", 2], ["color", 5], ["color", "blue", 8], ["color", 7], ["color", 8], ["size", 9]]],
             "Before time 3 nothing is stored; times 3..7 see \"red\"; from 8 on we see \"blue\"; \"size\" was never set."),
        ],
        hidden=lambda rng: [
            [["TimeMap", "get"], [[], ["a", 1]]],
            _timemap_ops(rng, 10, 2),
            _timemap_ops(rng, 200, 5),
            _timemap_ops(rng, 2000, 50),
            _timemap_ops(rng, 20000, 3),
            _timemap_ops(rng, 20000, 1, get_ratio=0.5),
            _timemap_ops(rng, 20000, 2000, get_ratio=0.3),
        ],
        reference='''
class TimeMap:
    def __init__(self):
        self.times = defaultdict(list)
        self.vals = defaultdict(list)

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.times[key].append(timestamp)
        self.vals[key].append(value)

    def get(self, key: str, timestamp: int) -> str:
        ts = self.times.get(key)
        if not ts:
            return ""
        i = bisect_right(ts, timestamp)
        return self.vals[key][i - 1] if i else ""
''',
    ),
    problem(
        slug="median-of-two-sorted-arrays",
        title="Median of Two Sorted Arrays",
        difficulty="HARD",
        topics=["binary-search"],
        tags=["binary-search", "array", "divide-and-conquer"],
        statement="""
You are given two arrays `nums1` and `nums2`, each sorted in non-decreasing order (either one may be empty, but not both). Return the median of all `m + n` values taken together.

The median is the middle value when the combined values are sorted; when the count is even, it is the average of the two middle values. Answers are compared with an absolute tolerance of `1e-5`.

The target complexity is O(log(m + n)).
""",
        constraints="- `0 <= m, n <= 1000`\n- `1 <= m + n <= 2000`\n- `-10^6 <= nums1[i], nums2[i] <= 10^6`",
        hints=["You never need to merge: it is enough to know how many elements of each array fall in the lower half.",
               "Binary search the number of elements taken from the shorter array; the count from the other array is then fixed."],
        editorial="Let `A` be the shorter array. Choose `i` elements from `A` and `j = (m + n + 1) // 2 - i` from `B` for the left half. The split is correct when `A[i-1] <= B[j]` and `B[j-1] <= A[i]` (treating out-of-range as minus/plus infinity). Binary search `i` in `[0, len(A)]`: if `A[i-1] > B[j]`, take fewer from `A`; otherwise take more. The median is the max of the left side (odd total) or the average of that and the min of the right side (even total). O(log(min(m, n))).",
        signature=fn("findMedianSortedArrays", [("nums1", "int[]"), ("nums2", "int[]")], "double"),
        samples=[([[2, 6, 9], [1, 4]], "Combined: 1 2 4 6 9, median 4."), ([[-3, 5], [0, 8]], "Combined: -3 0 5 8, median (0 + 5) / 2 = 2.5.")],
        hidden=_median_cases,
        reference='''
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        a, b = nums1, nums2
        if len(a) > len(b):
            a, b = b, a
        m, n = len(a), len(b)
        half = (m + n + 1) // 2
        lo, hi = 0, m
        INF = float("inf")
        while True:
            i = (lo + hi) // 2
            j = half - i
            a_left = a[i - 1] if i > 0 else -INF
            a_right = a[i] if i < m else INF
            b_left = b[j - 1] if j > 0 else -INF
            b_right = b[j] if j < n else INF
            if a_left > b_right:
                hi = i - 1
            elif b_left > a_right:
                lo = i + 1
            else:
                left = max(a_left, b_left)
                if (m + n) % 2:
                    return float(left)
                return (left + min(a_right, b_right)) / 2.0
''',
    ),
    problem(
        slug="merge-two-sorted-lists",
        title="Merge Two Sorted Lists",
        difficulty="EASY",
        topics=["linked-list"],
        tags=["linked-list", "recursion"],
        statement="""
`list1` and `list2` are the heads of two singly linked lists, each sorted in non-decreasing order. Combine them into one sorted list by relinking their existing nodes, and return its head.
""",
        constraints="- Each list has between `0` and `50` nodes.\n- `-100 <= Node.val <= 100`\n- Both lists are sorted in non-decreasing order.",
        hints=["A dummy head node removes the special case of choosing the first node.",
               "Repeatedly attach the smaller of the two current heads, then append whatever remains."],
        editorial="Create a dummy node and a `tail` pointer. While both lists are non-empty, attach the smaller head to `tail` and advance that list. Finally attach the non-empty remainder. O(m + n) time, O(1) extra space.",
        signature=fn("mergeTwoLists", [("list1", "ListNode"), ("list2", "ListNode")], "ListNode"),
        samples=[([[1, 4, 4, 10], [2, 4, 7]], "Nodes interleave in sorted order; equal values may come from either list."), ([[], [3, 8]], "One list is empty.")],
        hidden=_merge_two_cases,
        reference='''
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode(0)
        while list1 and list2:
            if list1.val <= list2.val:
                tail.next, list1 = list1, list1.next
            else:
                tail.next, list2 = list2, list2.next
            tail = tail.next
        tail.next = list1 or list2
        return dummy.next
''',
    ),
    problem(
        slug="remove-nth-node-from-end-of-list",
        title="Remove Nth Node From End of List",
        difficulty="MEDIUM",
        topics=["linked-list", "two-pointers"],
        tags=["linked-list", "two-pointers"],
        statement="""
Given the `head` of a singly linked list and a positive integer `n`, delete the node that is `n`-th from the end (the last node is 1st from the end) and return the head of the resulting list.

Can you do it in a single pass?
""",
        constraints="- The list has `sz` nodes, `1 <= sz <= 30`\n- `0 <= Node.val <= 100`\n- `1 <= n <= sz`",
        hints=["Advance one pointer `n` steps ahead, then move two pointers together until the leading one hits the end.",
               "Starting both pointers at a dummy node in front of `head` handles deleting the first node."],
        editorial="Put a dummy node before `head`. Move `fast` `n` nodes ahead of `slow` (both starting at the dummy), then advance both until `fast.next` is null. Now `slow.next` is the node to delete; unlink it and return `dummy.next`. One pass, O(1) extra space.",
        signature=fn("removeNthFromEnd", [("head", "ListNode"), ("n", "int")], "ListNode"),
        samples=[([[10, 20, 30, 40, 50], 4], "The 4th node from the end is 20."), ([[6], 1], "Removing the only node leaves an empty list.")],
        hidden=_remove_nth_cases,
        reference='''
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        fast = slow = dummy
        for _ in range(n):
            fast = fast.next
        while fast.next:
            fast, slow = fast.next, slow.next
        slow.next = slow.next.next
        return dummy.next
''',
    ),
    problem(
        slug="add-two-numbers",
        title="Add Two Numbers",
        difficulty="MEDIUM",
        topics=["linked-list", "math-geometry"],
        tags=["linked-list", "math"],
        statement="""
Two non-negative integers are stored as linked lists, one decimal digit per node, with the **least significant digit first**. For example, the number 470 is stored as `0 → 7 → 4`.

Given the heads `l1` and `l2`, return their sum as a linked list in the same format. Neither input has leading zeros, except the number zero itself, which is a single node holding `0`.
""",
        constraints="- Each list has between `1` and `100` nodes.\n- `0 <= Node.val <= 9`\n- No leading zeros, except for the number 0 itself.",
        hints=["Add digit by digit like on paper, carrying into the next position.",
               "Keep going while either list has nodes left or a carry remains."],
        editorial="Walk both lists together with a `carry`. At each step add the two current digits (0 for an exhausted list) and the carry, append `total % 10`, and set `carry = total // 10`. Stop when both lists are done and the carry is zero. O(max(m, n)) time; the numbers can be far larger than any machine integer, so do not convert them.",
        signature=fn("addTwoNumbers", [("l1", "ListNode"), ("l2", "ListNode")], "ListNode"),
        samples=[([[5, 8, 1], [7, 3]], "185 + 37 = 222."), ([[9, 9], [1]], "99 + 1 = 100: the carry adds a new digit.")],
        hidden=_add_two_cases,
        reference='''
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode(0)
        carry = 0
        while l1 or l2 or carry:
            total = carry
            if l1:
                total += l1.val
                l1 = l1.next
            if l2:
                total += l2.val
                l2 = l2.next
            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next
        return dummy.next
''',
    ),
    problem(
        slug="find-the-duplicate-number",
        title="Find the Duplicate Number",
        difficulty="MEDIUM",
        topics=["linked-list", "two-pointers"],
        tags=["fast-slow-pointers", "array", "binary-search"],
        statement="""
The array `nums` holds `n + 1` integers, each between `1` and `n` inclusive. Exactly one value occurs more than once (it may occur many times); every other value occurs at most once.

Return the repeated value. Do not modify `nums`, and use only O(1) extra space.
""",
        constraints="- `1 <= n <= 10^5`\n- `nums.length == n + 1`\n- `1 <= nums[i] <= n`\n- Exactly one value appears two or more times; all others appear at most once.",
        hints=["Think of index `i` as a node with an edge to index `nums[i]`. Starting from index 0, where does the walk end up?",
               "The repeated value is the entry point of the cycle in that walk — Floyd's cycle detection finds it."],
        editorial="Treat `i -> nums[i]` as a linked list starting at 0. Since no value is 0, index 0 is never entered again, and two indices pointing to the same value make that value the start of a cycle. Run Floyd's algorithm: move `slow` one step and `fast` two until they meet, then restart one pointer at 0 and move both one step at a time; they meet at the duplicate. O(n) time, O(1) space. (Binary searching on the value range while counting also works in O(n log n).)",
        signature=fn("findDuplicate", [("nums", "int[]")], "int"),
        samples=[([[3, 1, 4, 3, 2]], "3 appears twice."), ([[2, 2, 2, 2]], "The duplicate may fill the entire array.")],
        hidden=_dup_cases,
        reference='''
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        slow = fast = 0
        while True:
            slow = nums[slow]
            fast = nums[nums[fast]]
            if slow == fast:
                break
        slow = 0
        while slow != fast:
            slow, fast = nums[slow], nums[fast]
        return slow
''',
    ),
    problem(
        slug="lru-cache",
        title="LRU Cache",
        difficulty="MEDIUM",
        topics=["linked-list", "arrays-hashing"],
        tags=["linked-list", "hash-map", "design"],
        statement="""
Implement a fixed-size cache that evicts the **least recently used** entry when it runs out of room. Implement `LRUCache`:

- `LRUCache(capacity)` creates an empty cache able to hold `capacity` key-value pairs.
- `get(key)` returns the value stored for `key`, or `-1` if the key is not in the cache. A successful `get` counts as a use of that key.
- `put(key, value)` stores `value` under `key` (replacing any existing value) and counts as a use of `key`. If inserting a new key makes the cache exceed `capacity`, first remove the entry whose last use is the oldest.

Both operations must run in O(1) average time.

Tests list the operations and their arguments; the expected output lists each operation's return value (`null` for operations that return nothing).
""",
        constraints="- `1 <= capacity <= 3000`\n- `0 <= key <= 10^4`\n- `0 <= value <= 10^5`\n- At most `2 * 10^4` calls to `get` and `put`.",
        hints=["A hash map gives O(1) lookup, but you also need O(1) \"move to most recent\" and \"remove the oldest\".",
               "Pair the hash map with a doubly linked list ordered by recency; the map stores pointers to list nodes."],
        editorial="Keep a doubly linked list with sentinel head and tail, most recently used at one end, and a map from key to node. `get` unlinks the node and re-inserts it at the recent end. `put` updates an existing node the same way, or inserts a new node and, if the size now exceeds capacity, removes the node at the old end and deletes its key from the map. Every step is O(1). (In Python, `OrderedDict.move_to_end` and `popitem(last=False)` give the same behaviour.)",
        signature=cls("LRUCache", [("capacity", "int")], [("get", [("key", "int")], "int"), ("put", [("key", "int"), ("value", "int")], "void")]),
        samples=[
            ([["LRUCache", "put", "put", "get", "put", "get", "get", "put", "get"],
              [[2], [5, 50], [6, 60], [5], [7, 70], [6], [5], [5, 55], [5]]],
             "Reading 5 makes 6 the oldest, so inserting 7 evicts 6. Re-putting 5 overwrites its value without evicting."),
        ],
        hidden=lambda rng: [
            [["LRUCache", "get", "put", "get", "put", "get", "get"], [[1], [0], [0, 1], [0], [1, 2], [0], [1]]],
            _lru_ops(rng, 20, 2, 5),
            _lru_ops(rng, 300, 10, 30),
            _lru_ops(rng, 5000, 1, 10),
            _lru_ops(rng, 20000, 3000, 10000),
            _lru_ops(rng, 20000, 500, 1000, get_ratio=0.4),
            _lru_ops(rng, 20000, 3000, 4000, get_ratio=0.6),
        ],
        reference='''
class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.data = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key: int, value: int) -> None:
        if key in self.data:
            self.data.move_to_end(key)
        self.data[key] = value
        if len(self.data) > self.cap:
            self.data.popitem(last=False)
''',
    ),
    problem(
        slug="merge-k-sorted-lists",
        title="Merge K Sorted Lists",
        difficulty="HARD",
        topics=["linked-list", "heap"],
        tags=["linked-list", "heap", "divide-and-conquer"],
        statement="""
You get an array `lists` of `k` linked-list heads. Each list is sorted in non-decreasing order, and any of them may be empty (the array itself may also be empty).

Merge all of them into a single sorted linked list and return its head.
""",
        constraints="- `0 <= k <= 10^4`\n- `0 <= lists[i].length <= 500`\n- `-10^4 <= lists[i][j] <= 10^4`\n- Each list is sorted in non-decreasing order.\n- The total number of nodes is at most `10^4`.",
        hints=["Merging lists one at a time into a growing result can cost O(k * N). Can you always pick the overall smallest head quickly?",
               "A min-heap of the current heads, or pairwise merging in rounds, brings the cost down to O(N log k)."],
        editorial="Push the head of every non-empty list into a min-heap keyed by `(value, list index)`. Pop the smallest, append it to the result, and push its successor. Each of the `N` nodes enters and leaves the heap once: O(N log k) time, O(k) space. Divide and conquer (merge pairs of lists, halving `k` each round) has the same complexity.",
        signature=fn("mergeKLists", [("lists", "ListNode[]")], "ListNode"),
        samples=[([[[2, 6], [1, 3, 9], [4]]], "All six values in sorted order."), ([[[], []]], "Two empty lists merge into an empty list."), ([[]], "No lists at all.")],
        hidden=_merge_k_cases,
        reference='''
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = [(node.val, i, node) for i, node in enumerate(lists) if node]
        heapq.heapify(heap)
        dummy = tail = ListNode(0)
        while heap:
            _, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        tail.next = None
        return dummy.next
''',
    ),
    problem(
        slug="reverse-nodes-in-k-group",
        title="Reverse Nodes in K Group",
        difficulty="HARD",
        topics=["linked-list"],
        tags=["linked-list", "recursion"],
        statement="""
Given the `head` of a linked list and a positive integer `k`, split the list into consecutive blocks of `k` nodes from the front and reverse the order of the nodes inside each complete block. If the last block has fewer than `k` nodes, leave it as it is.

Rearrange the nodes themselves rather than swapping their values, and return the new head. Try to use only O(1) extra memory.
""",
        constraints="- The list has `n` nodes, `1 <= k <= n <= 5000`\n- `0 <= Node.val <= 1000`",
        hints=["Before reversing a block, check that `k` nodes actually remain.",
               "Track the node just before the block and the node just after it, so the reversed block can be stitched back in."],
        editorial="Use a dummy node; `prev` is the node before the current block. Walk `k` steps from `prev` to find the block's last node (stop if the list ends first). Reverse the `k` nodes between `prev.next` and that node, reconnect `prev` to the new first node and the old first node (now last) to the rest, then set `prev` to that old first node. O(n) time, O(1) space.",
        signature=fn("reverseKGroup", [("head", "ListNode"), ("k", "int")], "ListNode"),
        samples=[([[1, 2, 3, 4, 5, 6, 7], 3], "Blocks [1,2,3] and [4,5,6] flip; the leftover 7 stays."), ([[8, 9], 1], "With k = 1 nothing changes.")],
        hidden=_rev_k_cases,
        reference='''
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while True:
            last = prev
            for _ in range(k):
                last = last.next
                if last is None:
                    return dummy.next
            first, after = prev.next, last.next
            cur, back = first, after
            while cur is not after:
                cur.next, back, cur = back, cur, cur.next
            prev.next = last
            prev = first
''',
    ),
]
