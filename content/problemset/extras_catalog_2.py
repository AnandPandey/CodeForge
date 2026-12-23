"""
Another judged version of a NeetCode-list problem (original statement, LeetCode-compatible signature).
"""
from cf import problem, fn


def _sorted_with_runs(rng, n, lo, hi):
    return sorted(rng.randint(lo, hi) for _ in range(n))


def _range_cases(rng):
    big = _sorted_with_runs(rng, 100000, 0, 1000)
    mid_run = [3] * 20000 + [10] * 100000 + [25] * 20000          # long run in the middle
    spread = _sorted_with_runs(rng, 100000, -10**9, 10**9)
    return [
        [[], 0],                                                    # empty
        [[5], 5],                                                   # single, present
        [[5], 3],                                                   # single, absent
        [[7] * 1000, 7],                                            # everything equal
        [[1, 2, 3, 4, 5], 1],                                       # first element
        [[1, 2, 3, 4, 5], 5],                                       # last element
        [[2, 4, 4, 6, 8], 5],                                       # absent, between values
        [[2, 4, 4, 6, 8], 1],                                       # smaller than all
        [[2, 4, 4, 6, 8], 9],                                       # larger than all
        [big, big[len(big) // 2]],                                  # many duplicates, present
        [big, 1001],                                                # just above the maximum
        [mid_run, 10],                                              # run of 100k
        [mid_run, 11],                                              # absent next to a run
        [spread, spread[0]],                                        # extremes of the int range
        [spread, spread[-1]],
        [[-10**9, -10**9, 0, 10**9, 10**9], 10**9],
    ]


PROBLEMS = [
    problem(
        slug="find-first-and-last-position-of-element-in-sorted-array",
        title="Find First and Last Position of Element in Sorted Array",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search", "sorted-array"],
        statement="""
The integer array `nums` is sorted in non-decreasing order, so equal values sit next to each other in one run.

For a given `target`, report where its run begins and where it ends: return `[first, last]`, the smallest and the largest index `i` with `nums[i] == target`. If `target` does not occur at all, return `[-1, -1]`.

Aim for **O(log n)** time: a single left-to-right scan is too slow for the largest inputs you would meet in a real system.
""",
        constraints="- `0 <= nums.length <= 2 * 10^5`\n- `-10^9 <= nums[i], target <= 10^9`\n- `nums` is sorted in non-decreasing order",
        hints=[
            "A normal binary search finds *some* index of the target. Think about what you would change to keep searching after you find one.",
            "Write one search that returns the leftmost index with `nums[i] >= target`, then look for the end of the run with the same idea.",
        ],
        editorial="Two binary searches. `lower_bound(target)` is the first index with `nums[i] >= target`; `lower_bound(target + 1)` (or an upper bound) is one past the last equal value. If the lower bound is out of range or `nums[lo] != target`, the answer is `[-1, -1]`; otherwise it is `[lo, hi - 1]`. O(log n) time, O(1) space.",
        signature=fn("searchRange", [("nums", "int[]"), ("target", "int")], "int[]"),
        samples=[
            ([[2, 4, 4, 4, 9, 12], 4], "The 4s occupy indices 1 through 3."),
            ([[1, 3, 5], 4], "4 does not occur, so both positions are -1."),
        ],
        hidden=_range_cases,
        reference='''
from bisect import bisect_left, bisect_right

class Solution:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        lo = bisect_left(nums, target)
        if lo == len(nums) or nums[lo] != target:
            return [-1, -1]
        return [lo, bisect_right(nums, target) - 1]
''',
    ),
]
