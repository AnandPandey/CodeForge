"""
CodeForge original: a counting variation of the first/last-position search.
"""
from cf import problem, fn


def _sorted_with_runs(rng, n, lo, hi):
    return sorted(rng.randint(lo, hi) for _ in range(n))


def _cases(rng):
    big = _sorted_with_runs(rng, 100000, 0, 500)
    band = [4] * 30000 + [9] * 120000 + [17] * 30000
    spread = _sorted_with_runs(rng, 100000, -10**9, 10**9)
    dup_spread = spread + [spread[-1]] * 2500
    dup_spread.sort()
    return [
        [[], 0],                                                     # empty list
        [[6], 6],                                                    # single, present
        [[6], 2],                                                    # single, absent
        [[8] * 200000, 8],                                           # every element matches
        [[8] * 200000, 9],                                           # none match
        [[1, 2, 3, 4, 5], 1],                                        # first element only
        [[1, 2, 3, 4, 5], 5],                                        # last element only
        [[2, 4, 4, 6, 8], 5],                                        # absent, between values
        [[2, 4, 4, 6, 8], 4],                                        # a pair
        [[-3, -3, -3, 0, 0, 7], -3],                                 # negatives
        [big, big[len(big) // 3]],                                   # many duplicates, present
        [big, 501],                                                  # just above the maximum
        [band, 9],                                                   # run of 120k in the middle
        [band, 10],                                                  # absent next to a run
        [dup_spread, spread[-1]],                                    # extreme value with a long tail
        [[-10**9, -10**9, 0, 10**9, 10**9, 10**9], 10**9],
    ]


PROBLEMS = [
    problem(
        slug="target-frequency-in-sorted-array",
        title="Target Frequency in a Sorted Array",
        difficulty="MEDIUM",
        topics=["binary-search"],
        tags=["binary-search", "counting", "sorted-array"],
        statement="""
A stockroom scanner stores the item codes it has read as an integer array `nums`, sorted in non-decreasing order. A clerk asks how many units of one code are in stock.

Given `nums` and a `target` code, return how many times `target` appears in `nums`. If it never appears, return `0`.

The list can be very long and the clerk may ask again and again, so aim for **O(log n)** time per question rather than counting the matches one by one.
""",
        constraints="- `0 <= nums.length <= 2 * 10^5`\n- `-10^9 <= nums[i], target <= 10^9`\n- `nums` is sorted in non-decreasing order",
        hints=[
            "All copies of one value form a single block, so the answer is the block's length.",
            "The block's length is *(index just past its end) − (index of its start)*. Both indices come from a binary search for a boundary.",
        ],
        editorial="Count with two boundaries: `lower_bound(target)` is the first index with `nums[i] >= target`, and `upper_bound(target)` is the first index with `nums[i] > target`. Their difference is the number of copies of `target` (zero when it is absent). Two binary searches, O(log n) time and O(1) space.",
        signature=fn("countOccurrences", [("nums", "int[]"), ("target", "int")], "int"),
        samples=[
            ([[1, 1, 2, 2, 2, 2, 7], 2], "The value 2 appears four times in a row."),
            ([[3, 5, 8], 6], "6 is not in the list, so the count is 0."),
        ],
        hidden=_cases,
        reference='''
from bisect import bisect_left, bisect_right

class Solution:
    def countOccurrences(self, nums: List[int], target: int) -> int:
        return bisect_right(nums, target) - bisect_left(nums, target)
''',
    ),
]
