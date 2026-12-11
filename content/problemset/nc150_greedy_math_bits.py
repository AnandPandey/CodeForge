"""
NeetCode 150: Greedy, Math & Geometry and Bit Manipulation.

Statements, hints and editorials are original CodeForge writing; the problems
themselves are the well-known tasks listed in the NeetCode 150 (metadata:
content/vendor, MIT).
"""
from cf import problem, fn, cls, ints, distinct, word

INT_MIN, INT_MAX = -2**31, 2**31 - 1


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def _max_subarray_cases(rng):
    return [
        [[5]],
        [[-9999]],
        [[-3] * 50],
        [ints(rng, 20, -10000, -1)],
        [ints(rng, 30, -10, 10)],
        [ints(rng, 1000, -10000, 10000)],
        [[10000] * 1000],
        [ints(rng, 100000, -10000, 10000)],
        [[rng.choice([-1, 1]) * rng.randint(0, 10000) for _ in range(100000)]],
    ]


def _make_reachable(rng, nums, maxv):
    farthest = 0
    for i in range(len(nums) - 1):
        farthest = max(farthest, i + nums[i])
        if farthest <= i:
            nums[i] = rng.randint(1, maxv)
            farthest = i + nums[i]
    return nums


def _jump_game_cases(rng):
    n = 10000
    trap = [n - 2 - i for i in range(n - 1)] + [5]  # every index reaches exactly n-2, which is a 0
    return [
        [[0]],
        [[5]],
        [[0, 1]],
        [[1, 0]],
        [[2, 0, 0]],
        [[3, 0, 0, 0, 0]],
        [ints(rng, 50, 0, 3)],
        [_make_reachable(rng, ints(rng, 2000, 0, 3), 3)],
        [trap],
        [_make_reachable(rng, ints(rng, n, 0, 2), 2)],
        [[1] * (n - 1) + [0]],
        [[1] * 5000 + [0] + [100000] * 4999],
    ]


def _jump_game_ii_cases(rng):
    n = 10000
    return [
        [[0]],
        [[1000]],
        [[1, 0]],
        [[1] * 100],
        [_make_reachable(rng, ints(rng, 50, 0, 4), 4)],
        [_make_reachable(rng, ints(rng, 1000, 0, 10), 10)],
        [[1] * n],
        [_make_reachable(rng, ints(rng, n, 0, 3), 3)],
        [_make_reachable(rng, ints(rng, n, 0, 1000), 1000)],
        [[1000] * n],
    ]


def _gas_valid_starts(gas, cost):
    n = len(gas)
    P = [0] * (n + 1)
    for i in range(n):
        P[i + 1] = P[i] + gas[i] - cost[i]
    total = P[n]
    if total < 0:
        return []
    suf = P[:]
    for k in range(n - 1, -1, -1):
        suf[k] = min(suf[k], suf[k + 1])
    out, pre = [], P[0]
    for s in range(n):
        pre = min(pre, P[s])
        if suf[s] >= P[s] and total + pre >= P[s]:
            out.append(s)
    return out


def _gas_random(rng, n, slack):
    """Random instance with at most one valid start; slack > 0 tends to give a solvable one."""
    while True:
        gas = ints(rng, n, 0, 10000)
        cost = ints(rng, n, 0, 10000)
        diff = sum(gas) - sum(cost) - slack
        # move the totals so that sum(gas) - sum(cost) == slack (if possible within bounds)
        idx = list(range(n))
        rng.shuffle(idx)
        for i in idx:
            if diff == 0:
                break
            if diff > 0:
                d = min(diff, 10000 - cost[i])
                cost[i] += d
                diff -= d
            else:
                d = min(-diff, 10000 - gas[i])
                gas[i] += d
                diff += d
        if len(_gas_valid_starts(gas, cost)) <= 1:
            return [gas, cost]


def _gas_station_cases(rng):
    n = 100000
    # Every start before the last one travels almost all the way round before failing.
    v = [rng.randint(0, 9) for _ in range(n)]
    gas, cost = v[:], v[:]
    gas[n - 1] = cost[n - 1] + 1
    cost[n - 2] = gas[n - 2] + 1
    adversarial = [gas, cost]
    cases = [
        [[5], [5]],
        [[0], [1]],
        [[3], [0]],
        [[1, 2], [2, 1]],
        [[0, 0, 0, 9], [3, 3, 3, 0]],
        _gas_random(rng, 10, 0),
        _gas_random(rng, 10, 3),
        _gas_random(rng, 1000, -1),
        _gas_random(rng, 1000, 50),
        _gas_random(rng, 20000, 0),
        _gas_random(rng, 20000, -500),
        adversarial,
    ]
    for g, c in cases:
        assert len(_gas_valid_starts(g, c)) <= 1
    return cases


def _straight_hand(rng, groups, size, lo, hi):
    hand = []
    for _ in range(groups):
        s = rng.randint(lo, hi - size + 1)
        hand.extend(range(s, s + size))
    rng.shuffle(hand)
    return hand


def _hand_cases(rng):
    a = _straight_hand(rng, 2500, 4, 0, 60)
    b = a[:]
    b[rng.randrange(len(b))] += 1
    c = _straight_hand(rng, 100, 100, 999990000, 10**9)
    d = _straight_hand(rng, 1000, 10, 0, 10**9)
    d.pop()
    d.append(rng.randint(0, 10**9))
    return [
        [[7], 1],
        [[3, 1], 2],
        [[1, 3], 2],
        [[2, 2, 3, 3], 2],
        [[1, 2, 3, 4, 5], 2],
        [_straight_hand(rng, 10, 3, 0, 20), 3],
        [a, 4],
        [b, 4],
        [c, 100],
        [d, 10],
        [_straight_hand(rng, 1, 10000, 0, 10**9), 10000],
        [[0] * 10000, 1],
    ]


def _merge_triplet_case(rng, n, want):
    target = [rng.randint(1, 1000) for _ in range(3)]
    trip = []
    for _ in range(n):
        t = [rng.randint(1, 1000) for _ in range(3)]
        trip.append(t)
    if want:
        for j in range(3):
            t = [rng.randint(1, target[k]) for k in range(3)]
            t[j] = target[j]
            trip[rng.randrange(n)] = t
    else:
        j = rng.randrange(3)
        # no fully-usable triplet may reach target[j]
        for t in trip:
            if all(t[k] <= target[k] for k in range(3)) and t[j] == target[j]:
                t[j] = rng.randint(1, target[j] - 1) if target[j] > 1 else t[j] + 1
    return [trip, target]


def _merge_triplet_cases(rng):
    return [
        [[[1, 1, 1]], [1, 1, 1]],
        [[[1, 1, 2]], [1, 1, 1]],
        [[[5, 2, 7], [5, 2, 7]], [5, 2, 7]],
        [[[2, 5, 3], [1, 8, 4], [1, 7, 5]], [2, 7, 5]],
        _merge_triplet_case(rng, 10, True),
        _merge_triplet_case(rng, 10, False),
        _merge_triplet_case(rng, 1000, True),
        _merge_triplet_case(rng, 1000, False),
        _merge_triplet_case(rng, 30000, False),
        _merge_triplet_case(rng, 100000, True),
    ]


def _partition_cases(rng):
    blocks = "".join(word(rng, rng.randint(1, 30), c) for c in "abcdefghijklmnopqrstuvwxyz")[:500]
    return [
        ["z"],
        ["aaaa"],
        ["abcdefghijklmnopqrstuvwxyz"],
        ["abcba"],
        [word(rng, 40, "abcdefghij")],
        [word(rng, 500, "abc")],
        [word(rng, 500)],
        [blocks],
        ["".join(rng.sample("abcdefghijklmnopqrstuvwxyz", 26)) * 19 + "q"],
    ]


def _valid_parens(rng, pairs):
    s, open_, left = [], 0, pairs
    while left or open_:
        if left and (open_ == 0 or rng.random() < 0.5):
            s.append("(")
            open_ += 1
            left -= 1
        else:
            s.append(")")
            open_ -= 1
    return s


def _vps_true(rng, pairs, stars, swap):
    s = _valid_parens(rng, pairs)
    for i in rng.sample(range(len(s)), min(swap, len(s))):
        s[i] = "*"
    for _ in range(stars):
        s.insert(rng.randint(0, len(s)), "*")
    return "".join(s)


def _vps_cases(rng):
    return [
        ["*"],
        ["("],
        [")"],
        ["**"],
        [")*"],
        ["*("],
        [_vps_true(rng, 10, 3, 4)],
        ["".join(rng.choice("()*") for _ in range(30))],
        [_vps_true(rng, 45, 10, 30)],
        ["*" * 50 + "(" * 50],
        ["(" * 50 + "*" * 49 + ")"],
        ["(" + "*" * 98 + ")"],
    ]


def _matrix(rng, m, n, lo, hi):
    return [ints(rng, n, lo, hi) for _ in range(m)]


def _zeroes_matrix(rng, m, n, p):
    mat = _matrix(rng, m, n, INT_MIN, INT_MAX)
    for r in range(m):
        for c in range(n):
            if rng.random() < p:
                mat[r][c] = 0
    return mat


def _happy_cases(rng):
    return [[1], [2], [10], [19], [100], [1111111], [999999999], [INT_MAX], [rng.randint(1, INT_MAX)], [1000000000]]


def _pow_cases(rng):
    return [
        [1.0, INT_MIN],
        [-1.0, INT_MIN],
        [-1.0, INT_MAX],
        [7.5, 0],
        [-3.25, 0],
        [0.0, 7],
        [2.0, 13],
        [-2.0, 13],
        [0.5, -13],
        [10.0, -4],
        [1.000000001, INT_MAX],
        [0.999999999, INT_MIN],
        [-1.0000000005, INT_MAX],
        [1.00001, -300000],
        [99.9, 2],
        [-0.3, 9],
    ]


def _num_str(rng, n):
    if n == 1:
        return str(rng.randint(0, 9))
    return str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(n - 1))


def _multiply_cases(rng):
    return [
        ["0", "0"],
        ["1", "1"],
        ["9", "9"],
        ["0", "9" * 200],
        ["9" * 200, "9" * 200],
        ["1" + "0" * 199, "1" + "0" * 199],
        [_num_str(rng, 15), _num_str(rng, 3)],
        [_num_str(rng, 60), _num_str(rng, 60)],
        [_num_str(rng, 200), _num_str(rng, 1)],
        [_num_str(rng, 200), _num_str(rng, 199)],
    ]


def _detect_ops(rng, n, hi, count_share=0.4):
    ops, args = ["DetectSquares"], [[]]
    for _ in range(n):
        op = "count" if rng.random() < count_share else "add"
        ops.append(op)
        args.append([[rng.randint(0, hi), rng.randint(0, hi)]])
    return [ops, args]


def _detect_grid_ops(rng, n):
    """Points on a coarse lattice inside 0..1000 so that larger squares occur too."""
    ops, args = ["DetectSquares"], [[]]
    for _ in range(n):
        op = "count" if rng.random() < 0.35 else "add"
        ops.append(op)
        args.append([[rng.randrange(0, 1001, 125), rng.randrange(0, 1001, 125)]])
    return [ops, args]


def _detect_cases(rng):
    return [
        [["DetectSquares", "count"], [[], [[0, 0]]]],
        [["DetectSquares", "add", "add", "add", "count", "count"], [[], [[0, 0]], [[0, 0]], [[0, 0]], [[0, 0]], [[1000, 1000]]]],
        [["DetectSquares", "add", "add", "add", "add", "count", "count", "count"],
         [[], [[0, 0]], [[1000, 0]], [[0, 1000]], [[1000, 1000]], [[0, 0]], [[1000, 1000]], [[500, 500]]]],
        _detect_ops(rng, 30, 3),
        _detect_ops(rng, 300, 5),
        _detect_ops(rng, 3000, 3, 0.5),
        _detect_ops(rng, 2999, 12),
        _detect_ops(rng, 2999, 1000),
        _detect_grid_ops(rng, 2999),
    ]


def _single_number(rng, pairs, lo=-30000, hi=30000):
    vals = distinct(rng, pairs + 1, lo, hi)
    nums = vals[1:] * 2 + [vals[0]]
    rng.shuffle(nums)
    return [nums]


def _uint_cases(rng):
    return [
        [0], [1], [2], [2**31], [2**32 - 1], [2**31 - 1],
        [0xAAAAAAAA], [0x55555555], [0x0F0F0F0F], [0xF0000001],
        [rng.randint(0, 2**32 - 1)], [rng.randint(0, 2**32 - 1)],
    ]


def _missing(rng, n, missing=None):
    m = rng.randint(0, n) if missing is None else missing
    nums = [v for v in range(n + 1) if v != m]
    rng.shuffle(nums)
    return [nums]


def _get_sum_cases(rng):
    return [[0, 0], [1000, 1000], [-1000, -1000], [-1000, 1000], [1000, -1], [-1, 1], [-1, -1], [0, -7],
            [rng.randint(-1000, 1000), rng.randint(-1000, 1000)], [rng.randint(-1000, 0), rng.randint(0, 1000)]]


def _reverse_int_cases(rng):
    return [[0], [7], [-5], [10], [-100], [INT_MAX], [INT_MIN], [1534236469], [1463847412], [-2147483412],
            [-1563847412], [1000000003], [rng.randint(-99999, 99999)], [rng.randint(INT_MIN, INT_MAX)]]


# ---------------------------------------------------------------------------
# Problems
# ---------------------------------------------------------------------------
PROBLEMS = [
    # ---------------------------------------------------------------- Greedy
    problem(
        slug="maximum-subarray",
        title="Maximum Subarray",
        difficulty="MEDIUM",
        topics=["greedy", "dynamic-programming"],
        tags=["array", "kadane", "divide-and-conquer"],
        statement="""
You are given an integer array `nums`. Among all **non-empty contiguous** stretches of the array, find the one whose elements add up to the largest total, and return that total.

The array may contain negative numbers, so the best stretch can be a single element.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `-10^4 <= nums[i] <= 10^4`",
        hints=[
            "Suppose you know the best sum of a stretch that ends exactly at index i - 1. What is the best sum ending at index i?",
            "A running prefix whose sum has dropped below zero can never help whatever comes after it.",
        ],
        editorial="Kadane's algorithm: keep `cur`, the best sum of a stretch ending at the current index, as `max(x, cur + x)`, and track the maximum `cur` ever seen. O(n) time, O(1) space. A divide-and-conquer O(n log n) solution also exists.",
        signature=fn("maxSubArray", [("nums", "int[]")], "int"),
        samples=[
            ([[3, -4, 5, -1, 2, -6, 1]], "The stretch 5, -1, 2 adds up to 6, and nothing does better."),
            ([[-7, -2, -9]], "Every element is negative, so the best choice is the single element -2."),
        ],
        hidden=_max_subarray_cases,
        reference='''
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        best = cur = nums[0]
        for x in nums[1:]:
            cur = x if cur < 0 else cur + x
            if cur > best:
                best = cur
        return best
''',
    ),
    problem(
        slug="jump-game",
        title="Jump Game",
        difficulty="MEDIUM",
        topics=["greedy"],
        tags=["array", "greedy"],
        statement="""
You stand on index `0` of an integer array `nums`. The value `nums[i]` is the **longest** jump you may make from index `i`: from there you may move forward by any number of positions between `1` and `nums[i]` (a value of `0` means you cannot move from that index).

Return `true` if some sequence of jumps lands on the last index, and `false` otherwise.
""",
        constraints="- `1 <= nums.length <= 10^4`\n- `0 <= nums[i] <= 10^5`",
        hints=[
            "Walk left to right and keep the farthest index that is reachable so far.",
            "If you ever stand on an index beyond that farthest reach, you are stuck.",
        ],
        editorial="Track `reach`, the farthest index reachable from any index seen so far. For each `i`, if `i > reach` return false; otherwise set `reach = max(reach, i + nums[i])`. If the loop ends, the last index is reachable. Equivalently, walk backwards moving a goal post left whenever `i + nums[i] >= goal`. O(n) time, O(1) space.",
        signature=fn("canJump", [("nums", "int[]")], "boolean"),
        samples=[
            ([[1, 3, 0, 0, 2, 0]], "0 -> 1 -> 4 -> 5 reaches the last index."),
            ([[2, 1, 0, 3]], "Every route ends on index 2, whose value is 0, so index 3 is out of reach."),
        ],
        hidden=_jump_game_cases,
        reference='''
class Solution:
    def canJump(self, nums: List[int]) -> bool:
        reach = 0
        for i, x in enumerate(nums):
            if i > reach:
                return False
            if i + x > reach:
                reach = i + x
        return True
''',
    ),
    problem(
        slug="jump-game-ii",
        title="Jump Game II",
        difficulty="MEDIUM",
        topics=["greedy"],
        tags=["array", "greedy", "bfs"],
        statement="""
You start at index `0` of an integer array `nums`. From index `i` you may jump forward to any index `i + j` with `1 <= j <= nums[i]` (as long as it is inside the array).

Every input is built so that the last index can be reached. Return the **fewest** jumps needed to get there.
""",
        constraints="- `1 <= nums.length <= 10^4`\n- `0 <= nums[i] <= 1000`\n- The last index is always reachable from index `0`.",
        hints=[
            "Think of it as a breadth-first search where each level is a contiguous range of indices.",
            "The indices reachable with k jumps form one interval; the next interval ends at the farthest point reachable from it.",
        ],
        editorial="Greedy BFS by levels: keep the end of the current level `end` and the farthest index `far` reachable from inside it. Scan `i` from `0` to `n - 2`, updating `far = max(far, i + nums[i])`; when `i == end`, take one more jump and set `end = far`. O(n) time, O(1) space.",
        signature=fn("jump", [("nums", "int[]")], "int"),
        samples=[
            ([[3, 1, 4, 1, 1, 1, 2]], "Jump from 0 to 2, then from 2 straight to 6: two jumps."),
            ([[1, 1, 1]], "Each jump moves one step, so two jumps are needed."),
        ],
        hidden=_jump_game_ii_cases,
        reference='''
class Solution:
    def jump(self, nums: List[int]) -> int:
        jumps = end = far = 0
        for i in range(len(nums) - 1):
            if i + nums[i] > far:
                far = i + nums[i]
            if i == end:
                jumps += 1
                end = far
        return jumps
''',
    ),
    problem(
        slug="gas-station",
        title="Gas Station",
        difficulty="MEDIUM",
        topics=["greedy"],
        tags=["array", "greedy"],
        statement="""
There are `n` fuel stops arranged in a loop, numbered `0` to `n - 1`. At stop `i` you can take on `gas[i]` units of fuel, and driving from stop `i` to the next stop (`(i + 1) % n`) burns `cost[i]` units. Your tank has no capacity limit and starts empty.

Pick a starting stop, fill up there, and drive around the loop once, refuelling at every stop. The trip fails if the fuel needed for a leg exceeds what is in the tank.

Return the index of the stop from which a full lap succeeds, or `-1` if no such stop exists. The inputs guarantee that at most one starting stop works.
""",
        constraints="- `1 <= n <= 10^5`\n- `gas.length == cost.length == n`\n- `0 <= gas[i], cost[i] <= 10^4`\n- At most one starting stop completes the lap.",
        hints=[
            "If the total fuel is less than the total cost, no start can work.",
            "If you start at s and first run dry on the way to stop k, then no stop between s and k can be the answer either.",
        ],
        editorial="If `sum(gas) < sum(cost)` return `-1`. Otherwise scan once with a running tank; whenever it drops below zero after stop `i`, restart the candidate at `i + 1` with an empty tank. Any stop skipped this way reaches the failure point with even less fuel, so the final candidate is the answer. O(n) time, O(1) space.",
        signature=fn("canCompleteCircuit", [("gas", "int[]"), ("cost", "int[]")], "int"),
        samples=[
            ([[2, 6, 1, 3], [3, 2, 4, 3]], "From stop 1 the tank reads 4, 1, 1 and finally 0 after the last leg, never negative."),
            ([[1, 2, 3], [2, 3, 2]], "The loop needs 7 units in total but only 6 are available, so the answer is -1."),
        ],
        hidden=_gas_station_cases,
        reference='''
class Solution:
    def canCompleteCircuit(self, gas: List[int], cost: List[int]) -> int:
        if sum(gas) < sum(cost):
            return -1
        start = tank = 0
        for i in range(len(gas)):
            tank += gas[i] - cost[i]
            if tank < 0:
                start, tank = i + 1, 0
        return start
''',
    ),
    problem(
        slug="hand-of-straights",
        title="Hand of Straights",
        difficulty="MEDIUM",
        topics=["greedy", "arrays-hashing"],
        tags=["hash-map", "sorting", "greedy"],
        statement="""
A player holds a hand of cards, each showing an integer; `hand[i]` is the value of the `i`-th card. They want to split the whole hand into groups of exactly `groupSize` cards, where each group is a run of consecutive values (for example `4, 5, 6`).

Return `true` if every card can be placed in such a group, and `false` otherwise.
""",
        constraints="- `1 <= hand.length <= 10^4`\n- `0 <= hand[i] <= 10^9`\n- `1 <= groupSize <= hand.length`",
        hints=[
            "The smallest remaining card must be the start of some group.",
            "Count the cards, then repeatedly start a group at the smallest value that still has copies left.",
        ],
        editorial="If `len(hand) % groupSize != 0` the answer is false. Count every value, then process values in sorted order: when value `v` still has `c > 0` copies, it must start `c` groups, so each of `v + 1 .. v + groupSize - 1` needs at least `c` copies; subtract `c` from each or fail. O(n log n) time for the sort.",
        signature=fn("isNStraightHand", [("hand", "int[]"), ("groupSize", "int")], "boolean"),
        samples=[
            ([[5, 3, 4, 6, 2, 7], 3], "The groups 2, 3, 4 and 5, 6, 7 use every card."),
            ([[1, 2, 2, 3, 4, 4], 3], "1, 2, 3 is forced first, leaving 2, 4, 4, which is not a run."),
        ],
        hidden=_hand_cases,
        reference='''
class Solution:
    def isNStraightHand(self, hand: List[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        for v in sorted(count):
            c = count[v]
            if c == 0:
                continue
            for w in range(v, v + groupSize):
                if count[w] < c:
                    return False
                count[w] -= c
        return True
''',
    ),
    problem(
        slug="merge-triplets-to-form-target-triplet",
        title="Merge Triplets to Form Target Triplet",
        difficulty="MEDIUM",
        topics=["greedy"],
        tags=["array", "greedy"],
        statement="""
You have a list of `triplets`, each a list of three integers, and a `target` triplet `[x, y, z]`.

One operation picks two different triplets `i` and `j` and overwrites triplet `j` with their position-wise maximum: `triplets[j] = [max(a_i, a_j), max(b_i, b_j), max(c_i, c_j)]`. You may perform any number of operations (including none).

Return `true` if, after some sequence of operations, `target` appears as one of the triplets, and `false` otherwise.
""",
        constraints="- `1 <= triplets.length <= 10^5`\n- `triplets[i].length == target.length == 3`\n- `1 <= triplets[i][k], target[k] <= 1000`",
        hints=[
            "Merging can only increase values. Which triplets can never take part in building the target?",
            "Among the triplets that are safe to use, check whether each of the three target values is matched by at least one of them.",
        ],
        editorial="A triplet with any component larger than the target would push that component past the target forever, so ignore it. Merging all remaining triplets yields their component-wise maximum, which never exceeds the target; the answer is true exactly when each target component is achieved by some safe triplet. O(n) time, O(1) space.",
        signature=fn("mergeTriplets", [("triplets", "int[][]"), ("target", "int[]")], "boolean"),
        samples=[
            ([[[4, 1, 2], [1, 6, 1], [3, 3, 3]], [4, 6, 3]], "All three triplets fit under the target, and merging them gives exactly 4, 6, 3."),
            ([[[1, 4, 2], [3, 1, 5], [2, 3, 1]], [3, 4, 2]], "The only triplet with a 3 in front also carries a 5, which would overshoot the last value."),
        ],
        hidden=_merge_triplet_cases,
        reference='''
class Solution:
    def mergeTriplets(self, triplets: List[List[int]], target: List[int]) -> bool:
        x, y, z = target
        got = [False, False, False]
        for a, b, c in triplets:
            if a <= x and b <= y and c <= z:
                if a == x: got[0] = True
                if b == y: got[1] = True
                if c == z: got[2] = True
        return all(got)
''',
    ),
    problem(
        slug="partition-labels",
        title="Partition Labels",
        difficulty="MEDIUM",
        topics=["greedy", "two-pointers"],
        tags=["string", "hash-map", "greedy"],
        statement="""
Split the lowercase string `s` into as **many** consecutive pieces as possible such that every letter occurs in at most one piece. Joining the pieces in order must give back `s`.

Return the lengths of the pieces, from left to right.
""",
        constraints="- `1 <= s.length <= 500`\n- `s` contains only lowercase English letters.",
        hints=[
            "Record the last position of every letter.",
            "A piece that starts at some index cannot end before the last occurrence of any letter it contains.",
        ],
        editorial="Store `last[c]` for every letter. Scan with `end = max(end, last[s[i]])`; when `i == end`, the current piece is closed: emit its length and start a new piece at `i + 1`. O(n) time, O(1) extra space (26 letters).",
        signature=fn("partitionLabels", [("s", "string")], "list<int>"),
        samples=[
            (["abacdcdeff"], "The pieces are \"aba\", \"cdcd\", \"e\" and \"ff\"."),
            (["xyzx"], "The two x's force the whole string into one piece."),
        ],
        hidden=_partition_cases,
        reference='''
class Solution:
    def partitionLabels(self, s: str) -> List[int]:
        last = {c: i for i, c in enumerate(s)}
        out, start, end = [], 0, 0
        for i, c in enumerate(s):
            end = max(end, last[c])
            if i == end:
                out.append(end - start + 1)
                start = i + 1
        return out
''',
    ),
    problem(
        slug="valid-parenthesis-string",
        title="Valid Parenthesis String",
        difficulty="MEDIUM",
        topics=["greedy", "dynamic-programming"],
        tags=["string", "greedy", "stack"],
        statement="""
The string `s` consists only of the characters `'('`, `')'` and `'*'`. Each `'*'` is a wildcard that you may replace by `'('`, by `')'`, or by nothing at all, independently of the other wildcards.

Return `true` if some choice of replacements turns `s` into a balanced parenthesis string (every `'('` closed by a later `')'`, and no `')'` without a matching earlier `'('`; the empty string is balanced). Otherwise return `false`.
""",
        constraints="- `1 <= s.length <= 100`\n- `s[i]` is `'('`, `')'` or `'*'`.",
        hints=[
            "Instead of one count of open parentheses, track the range of counts that are possible so far.",
            "A `'*'` widens the range by one in each direction; the lower end never needs to go below zero.",
        ],
        editorial="Keep `lo` and `hi`, the minimum and maximum number of unmatched `'('` over all choices so far. `'('` increments both, `')'` decrements both, `'*'` decrements `lo` and increments `hi`. If `hi < 0` the prefix can never be fixed: return false. Clamp `lo` at 0. At the end the string is valid iff `lo == 0`. O(n) time, O(1) space; an O(n^3) interval DP also works.",
        signature=fn("checkValidString", [("s", "string")], "boolean"),
        samples=[
            (["*)(*"], "Use the first star as '(' and the last as ')' to get \"()()\"."),
            (["(()*("], "The final '(' can never be closed."),
        ],
        hidden=_vps_cases,
        reference='''
class Solution:
    def checkValidString(self, s: str) -> bool:
        lo = hi = 0
        for ch in s:
            if ch == "(":
                lo += 1
                hi += 1
            elif ch == ")":
                lo -= 1
                hi -= 1
            else:
                lo -= 1
                hi += 1
            if hi < 0:
                return False
            if lo < 0:
                lo = 0
        return lo == 0
''',
    ),
    # ---------------------------------------------------------------- Math & Geometry
    problem(
        slug="rotate-image",
        title="Rotate Image",
        difficulty="MEDIUM",
        topics=["math-geometry", "arrays-hashing"],
        tags=["matrix", "in-place"],
        statement="""
`matrix` is an `n x n` grid of integers representing an image. Turn the image a quarter turn **clockwise**, so that the first row becomes the last column, the second row becomes the second-to-last column, and so on.

Do it **in place**: change `matrix` itself rather than building a second grid. The function returns nothing; the judge prints `matrix` after your function returns.
""",
        constraints="- `n == matrix.length == matrix[i].length`\n- `1 <= n <= 20`\n- `-1000 <= matrix[i][j] <= 1000`",
        hints=[
            "A clockwise quarter turn equals a transpose followed by reversing each row.",
            "Alternatively, rotate the four cells of every 'ring position' at once.",
        ],
        editorial="Transpose the matrix (swap `matrix[i][j]` with `matrix[j][i]` for `j > i`), then reverse every row. Each step is in place. O(n^2) time, O(1) extra space.",
        signature=fn("rotate", [("matrix", "int[][]")], "void", output_param=0),
        samples=[
            ([[[1, 2], [3, 4]]], "The left column 1, 3 read bottom-up becomes the top row."),
            ([[[7, 0, 2], [4, 8, 1], [6, 3, 5]]], "Row 7, 0, 2 ends up as the rightmost column."),
        ],
        hidden=lambda rng: [
            [[[5]]],
            [[[-1000, 1000], [0, 1]]],
            [_matrix(rng, 3, 3, -9, 9)],
            [_matrix(rng, 4, 4, -1000, 1000)],
            [_matrix(rng, 5, 5, -1000, 1000)],
            [[[r * 20 + c for c in range(20)] for r in range(20)]],
            [_matrix(rng, 19, 19, -1000, 1000)],
            [_matrix(rng, 20, 20, -1000, 1000)],
        ],
        reference='''
class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
        for row in matrix:
            row.reverse()
''',
    ),
    problem(
        slug="spiral-matrix",
        title="Spiral Matrix",
        difficulty="MEDIUM",
        topics=["math-geometry", "arrays-hashing"],
        tags=["matrix", "simulation"],
        statement="""
Given an `m x n` integer grid `matrix`, list all of its elements in **spiral order**: start at the top-left corner, walk right along the top row, then down the right column, then left along the bottom row, then up the left column, and keep circling inward until every cell has been visited exactly once.
""",
        constraints="- `1 <= m, n <= 10`\n- `-100 <= matrix[i][j] <= 100`",
        hints=["Keep four boundaries (top, bottom, left, right) and shrink one after walking each side."],
        editorial="Maintain `top`, `bottom`, `left`, `right`. Walk the top row and increment `top`, walk the right column and decrement `right`, then — only if rows remain — the bottom row backwards, and — only if columns remain — the left column upwards. Repeat while the bounds are valid. O(mn) time.",
        signature=fn("spiralOrder", [("matrix", "int[][]")], "list<int>"),
        samples=[
            ([[[1, 2, 3, 4], [5, 6, 7, 8]]], "Across the top, then back along the bottom: 1 2 3 4 8 7 6 5."),
            ([[[1], [2], [3]]], "A single column is read top to bottom."),
        ],
        hidden=lambda rng: [
            [[[42]]],
            [[ints(rng, 10, -100, 100)]],
            [[[v] for v in ints(rng, 10, -100, 100)]],
            [_matrix(rng, 2, 2, -100, 100)],
            [_matrix(rng, 3, 7, -100, 100)],
            [_matrix(rng, 7, 3, -100, 100)],
            [_matrix(rng, 5, 5, -100, 100)],
            [[[r * 10 + c for c in range(10)] for r in range(10)]],
            [_matrix(rng, 9, 10, -100, 100)],
            [_matrix(rng, 10, 9, -100, 100)],
        ],
        reference='''
class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        out = []
        top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                out.append(matrix[top][c])
            top += 1
            for r in range(top, bottom + 1):
                out.append(matrix[r][right])
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    out.append(matrix[bottom][c])
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    out.append(matrix[r][left])
                left += 1
        return out
''',
    ),
    problem(
        slug="set-matrix-zeroes",
        title="Set Matrix Zeroes",
        difficulty="MEDIUM",
        topics=["math-geometry", "arrays-hashing"],
        tags=["matrix", "in-place"],
        statement="""
Given an `m x n` integer grid `matrix`, find every cell that holds `0` and clear its **entire row and entire column** to `0`. Only the zeros present in the original grid trigger clearing — cells that become zero because of this step do not spread further.

Modify `matrix` **in place**. The function returns nothing; the judge prints `matrix` after your function returns. Try to use only constant extra memory.
""",
        constraints="- `1 <= m, n <= 200`\n- `-2^31 <= matrix[i][j] <= 2^31 - 1`",
        hints=[
            "First collect which rows and which columns must be cleared, then clear them.",
            "For O(1) extra space, use the first row and first column as the markers, remembering separately whether they themselves contained a zero.",
        ],
        editorial="Record whether row 0 and column 0 contain a zero. For every other cell that is 0, mark `matrix[i][0] = 0` and `matrix[0][j] = 0`. Then clear every inner cell whose row or column is marked, and finally clear row 0 and column 0 if needed. O(mn) time, O(1) extra space.",
        signature=fn("setZeroes", [("matrix", "int[][]")], "void", output_param=0),
        samples=[
            ([[[4, 0, 6], [2, 5, 9], [7, 8, 0]]], "Zeros at (0,1) and (2,2) clear rows 0 and 2 and columns 1 and 2, leaving only 2 in the middle row."),
            ([[[1, 2], [3, 4]]], "No zeros, so nothing changes."),
        ],
        hidden=lambda rng: [
            [[[0]]],
            [[[-7]]],
            [[[1, 0, 3, 4]]],
            [[[1], [2], [0]]],
            [[[0, 1], [1, 1]]],
            [_zeroes_matrix(rng, 5, 6, 0.1)],
            [_zeroes_matrix(rng, 30, 20, 0.01)],
            [_zeroes_matrix(rng, 200, 200, 0.0002)],
            [_zeroes_matrix(rng, 200, 199, 0.0)],
            [[[INT_MIN, INT_MAX, 0], [INT_MAX, INT_MIN, 5]]],
        ],
        reference='''
class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        rows = {i for i in range(m) for j in range(n) if matrix[i][j] == 0}
        cols = {j for i in range(m) for j in range(n) if matrix[i][j] == 0}
        for i in range(m):
            for j in range(n):
                if i in rows or j in cols:
                    matrix[i][j] = 0
''',
    ),
    problem(
        slug="happy-number",
        title="Happy Number",
        difficulty="EASY",
        topics=["math-geometry", "arrays-hashing"],
        tags=["math", "hash-set", "fast-slow-pointers"],
        statement="""
Take a positive integer and repeatedly replace it with the sum of the squares of its decimal digits. A number is called **happy** if this process eventually produces `1`; otherwise the values cycle forever without ever reaching `1`.

Given `n`, return `true` if it is happy and `false` if it is not.
""",
        constraints="- `1 <= n <= 2^31 - 1`",
        hints=[
            "The sequence either reaches 1 or repeats a value. How can you notice a repeat?",
            "After one step every value is small (at most a few hundred), so the cycle is short.",
        ],
        editorial="Iterate the digit-square map and remember visited values in a set; stop at `1` (happy) or at a repeat (not happy). Floyd's slow/fast pointers avoid the set. Each step shrinks large numbers quickly, so this is effectively O(log n).",
        signature=fn("isHappy", [("n", "int")], "boolean"),
        samples=[
            ([7], "7 -> 49 -> 97 -> 130 -> 10 -> 1."),
            ([4], "4 -> 16 -> 37 -> 58 -> 89 -> 145 -> 42 -> 20 -> 4 loops without reaching 1."),
        ],
        hidden=_happy_cases,
        reference='''
class Solution:
    def isHappy(self, n: int) -> bool:
        seen = set()
        while n != 1 and n not in seen:
            seen.add(n)
            n = sum(int(d) ** 2 for d in str(n))
        return n == 1
''',
    ),
    problem(
        slug="plus-one",
        title="Plus One",
        difficulty="EASY",
        topics=["math-geometry"],
        tags=["array", "math"],
        statement="""
A non-negative integer is stored as the array `digits`, most significant digit first, one decimal digit per element. The number has no leading zeros (the number zero itself is `[0]`).

Return the digits of that number plus one, in the same format.
""",
        constraints="- `1 <= digits.length <= 100`\n- `0 <= digits[i] <= 9`\n- No leading zeros, except for the number 0 itself.",
        hints=["Add from the last digit, carrying while you see 9s.", "If every digit was 9, the result is one digit longer."],
        editorial="Walk from the end: a digit below 9 is incremented and the array returned; a 9 becomes 0 and the carry moves left. If the carry falls off the front, prepend a 1. O(n) time.",
        signature=fn("plusOne", [("digits", "int[]")], "int[]"),
        samples=[
            ([[4, 9, 9]], "499 + 1 = 500."),
            ([[9]], "9 + 1 = 10 needs an extra digit."),
        ],
        hidden=lambda rng: [
            [[0]],
            [[8]],
            [[1, 0]],
            [[9, 9]],
            [[9] * 100],
            [[1] + [9] * 99],
            [[rng.randint(1, 9)] + ints(rng, 99, 0, 9)],
            [[rng.randint(1, 9)] + ints(rng, 20, 0, 9) + [9] * 5],
        ],
        reference='''
class Solution:
    def plusOne(self, digits: List[int]) -> List[int]:
        digits = digits[:]
        for i in range(len(digits) - 1, -1, -1):
            if digits[i] < 9:
                digits[i] += 1
                return digits
            digits[i] = 0
        return [1] + digits
''',
    ),
    problem(
        slug="powx-n",
        title="Pow(x, n)",
        difficulty="MEDIUM",
        topics=["math-geometry"],
        tags=["math", "recursion", "fast-exponentiation"],
        statement="""
Compute `x` raised to the integer power `n`, where `x` is a floating-point number and `n` is any 32-bit signed integer (it may be zero or negative).

Answers are accepted if they are within `10^-5` of the expected value, absolutely or relatively.
""",
        constraints="- `-100.0 < x < 100.0`\n- `-2^31 <= n <= 2^31 - 1`\n- `x != 0` or `n > 0`\n- `-10^4 <= x^n <= 10^4`",
        hints=[
            "Multiplying n times is far too slow when n is around two billion.",
            "x^n = (x^(n/2))^2, times one more x when n is odd. For negative n, use 1/x and -n — and mind that -(-2^31) does not fit in an int.",
        ],
        editorial="Binary exponentiation: while `n > 0`, multiply the result by `x` when the low bit of `n` is set, square `x`, and shift `n` right. For negative `n`, invert `x` and negate `n` using a 64-bit integer so that `n = -2^31` does not overflow. O(log |n|) time.",
        signature=fn("myPow", [("x", "double"), ("n", "int")], "double"),
        samples=[
            ([3.0, 4], "3 * 3 * 3 * 3 = 81."),
            ([2.0, -3], "2^-3 = 1 / 8 = 0.125."),
        ],
        hidden=_pow_cases,
        reference='''
class Solution:
    def myPow(self, x: float, n: int) -> float:
        if n < 0:
            x, n = 1 / x, -n
        result = 1.0
        while n:
            if n & 1:
                result *= x
            x *= x
            n >>= 1
        return result
''',
    ),
    problem(
        slug="multiply-strings",
        title="Multiply Strings",
        difficulty="MEDIUM",
        topics=["math-geometry"],
        tags=["string", "math", "simulation"],
        statement="""
Two non-negative integers are given as decimal strings `num1` and `num2`. Return their product, also as a decimal string with no leading zeros.

Do not convert the whole inputs to built-in big-integer types or parse them as numbers directly; work with the digits.
""",
        constraints="- `1 <= num1.length, num2.length <= 200`\n- Both strings contain only digits.\n- Neither has leading zeros, except the number `\"0\"` itself.",
        hints=[
            "The product of an m-digit and an n-digit number has at most m + n digits.",
            "Digit i of num1 times digit j of num2 contributes to position i + j + 1 of the result array (counting from the left).",
        ],
        editorial="Allocate an array of `m + n` zeros. For every pair of digits, add `d1 * d2` at index `i + j + 1`, push the carry to `i + j`. Strip leading zeros and join (return `\"0\"` if nothing remains). O(mn) time.",
        signature=fn("multiply", [("num1", "string"), ("num2", "string")], "string"),
        samples=[
            (["12", "34"], "12 * 34 = 408."),
            (["0", "987"], "Anything times zero is \"0\"."),
        ],
        hidden=_multiply_cases,
        reference='''
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        m, n = len(num1), len(num2)
        res = [0] * (m + n)
        for i in range(m - 1, -1, -1):
            d1 = ord(num1[i]) - 48
            for j in range(n - 1, -1, -1):
                total = res[i + j + 1] + d1 * (ord(num2[j]) - 48)
                res[i + j + 1] = total % 10
                res[i + j] += total // 10
        out = "".join(map(str, res)).lstrip("0")
        return out or "0"
''',
    ),
    problem(
        slug="detect-squares",
        title="Detect Squares",
        difficulty="MEDIUM",
        topics=["math-geometry", "arrays-hashing"],
        tags=["design", "hash-map", "geometry"],
        statement="""
Build a structure that stores points on a grid and answers square-counting queries. Implement `DetectSquares`:

- `DetectSquares()` creates an empty structure.
- `add(point)` stores the point `[x, y]`. The same point may be added several times; each copy counts separately.
- `count(point)` takes a query point `[qx, qy]` and returns how many ways you can choose **three stored points** that, together with the query point, form the corners of an **axis-aligned square with positive side length**. Copies of the same coordinates are different choices.

The query point itself is not stored by `count`.

Tests list the operations and their arguments; the expected output lists each return value (`null` for `add`).
""",
        constraints="- `point.length == 2`\n- `0 <= x, y <= 1000`\n- At most `3000` calls in total to `add` and `count`.",
        hints=[
            "Fix the query point. A square is determined by choosing the corner diagonally opposite to it.",
            "For a diagonal corner (x, y) with |x - qx| == |y - qy| > 0, the other two corners are (x, qy) and (qx, y); multiply their counts.",
        ],
        editorial="Keep a hash map from point to multiplicity (and a list of distinct points). For `count(qx, qy)`, loop over distinct stored points `(x, y)` with `|x - qx| == |y - qy| != 0` and add `cnt[x, y] * cnt[x, qy] * cnt[qx, y]`. `add` is O(1) and `count` is O(number of distinct points).",
        signature=cls("DetectSquares", [], [("add", [("point", "int[]")], "void"), ("count", [("point", "int[]")], "int")]),
        samples=[
            ([["DetectSquares", "add", "add", "add", "count", "add", "count", "count"],
              [[], [[2, 2]], [[5, 2]], [[5, 5]], [[2, 5]], [[5, 5]], [[2, 5]], [[4, 4]]]],
             "The first query finds the square (2,2), (5,2), (5,5). After a second copy of (5,5) the same query finds 2. Nothing forms a square with (4,4)."),
        ],
        hidden=_detect_cases,
        reference='''
class DetectSquares:
    def __init__(self):
        self.cnt = defaultdict(int)

    def add(self, point: List[int]) -> None:
        self.cnt[(point[0], point[1])] += 1

    def count(self, point: List[int]) -> int:
        qx, qy = point
        cnt = self.cnt
        total = 0
        for (x, y), c in list(cnt.items()):
            if x != qx and abs(x - qx) == abs(y - qy):
                total += c * cnt.get((x, qy), 0) * cnt.get((qx, y), 0)
        return total
''',
    ),
    # ---------------------------------------------------------------- Bit Manipulation
    problem(
        slug="single-number",
        title="Single Number",
        difficulty="EASY",
        topics=["bit-manipulation"],
        tags=["array", "xor"],
        statement="""
In the non-empty integer array `nums`, every value occurs exactly twice except one value, which occurs only once. Return that lone value.

Aim for linear time and constant extra memory.
""",
        constraints="- `1 <= nums.length <= 3 * 10^4`\n- `-3 * 10^4 <= nums[i] <= 3 * 10^4`\n- Every element appears twice except exactly one, which appears once.",
        hints=["What is `a ^ a`? What is `a ^ 0`?"],
        editorial="XOR is associative and commutative, `a ^ a = 0` and `a ^ 0 = a`, so XOR-ing all elements cancels every pair and leaves the single value. O(n) time, O(1) space.",
        signature=fn("singleNumber", [("nums", "int[]")], "int"),
        samples=[
            ([[5, 8, 5]], "5 appears twice; 8 appears once."),
            ([[-3]], "A single element is its own answer."),
        ],
        hidden=lambda rng: [
            [[0]],
            [[30000, -30000, 30000]],
            [[0, 1, 1]],
            _single_number(rng, 5),
            _single_number(rng, 100, -5, 1000),
            _single_number(rng, 5000),
            _single_number(rng, 14999),
            _single_number(rng, 14999, -30000, -1),
        ],
        reference='''
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        acc = 0
        for x in nums:
            acc ^= x
        return acc
''',
    ),
    problem(
        slug="number-of-1-bits",
        title="Number of 1 Bits",
        difficulty="EASY",
        topics=["bit-manipulation"],
        tags=["bit-manipulation"],
        statement="""
Given an unsigned 32-bit integer `n`, return how many bits of its binary representation are `1` (its *population count*, or Hamming weight).

In languages without unsigned 32-bit integers (such as Java), `n` arrives as a signed `int` holding the same 32 bits, so values of `2^31` and above appear negative.
""",
        constraints="- `0 <= n <= 2^32 - 1` (as an unsigned 32-bit value)",
        hints=["Check the lowest bit and shift right, 32 times.", "`n & (n - 1)` removes the lowest set bit."],
        editorial="Repeatedly clear the lowest set bit with `n &= n - 1` and count the iterations; the loop runs once per set bit. In Java use `n != 0` as the condition (not `n > 0`) so negative inputs work. O(1) time.",
        signature=fn("hammingWeight", [("n", "uint32")], "int"),
        samples=[
            ([13], "13 is 1101 in binary: three 1 bits."),
            ([2147483648], "2^31 has only its top bit set."),
        ],
        hidden=_uint_cases,
        reference='''
class Solution:
    def hammingWeight(self, n: int) -> int:
        n &= 0xFFFFFFFF
        count = 0
        while n:
            n &= n - 1
            count += 1
        return count
''',
    ),
    problem(
        slug="counting-bits",
        title="Counting Bits",
        difficulty="EASY",
        topics=["bit-manipulation", "dynamic-programming"],
        tags=["bit-manipulation", "dynamic-programming"],
        statement="""
Given a non-negative integer `n`, return an array `ans` of length `n + 1` in which `ans[i]` is the number of `1` bits in the binary representation of `i`, for every `0 <= i <= n`.

Try to do it in a single linear pass rather than counting each number's bits from scratch.
""",
        constraints="- `0 <= n <= 10^5`",
        hints=["How does the bit count of `i` relate to the bit count of `i >> 1`?"],
        editorial="`i` has the same bits as `i >> 1`, plus its own lowest bit, so `ans[i] = ans[i >> 1] + (i & 1)`. (Equivalently `ans[i] = ans[i & (i - 1)] + 1`.) O(n) time.",
        signature=fn("countBits", [("n", "int")], "int[]"),
        samples=[
            ([4], "0, 1, 10, 11, 100 in binary have 0, 1, 1, 2, 1 ones."),
            ([0], "Only the number 0."),
        ],
        hidden=lambda rng: [[1], [2], [7], [16], [1000], [65535], [rng.randint(50000, 99999)], [100000]],
        reference='''
class Solution:
    def countBits(self, n: int) -> List[int]:
        ans = [0] * (n + 1)
        for i in range(1, n + 1):
            ans[i] = ans[i >> 1] + (i & 1)
        return ans
''',
    ),
    problem(
        slug="reverse-bits",
        title="Reverse Bits",
        difficulty="EASY",
        topics=["bit-manipulation"],
        tags=["bit-manipulation"],
        statement="""
Given an unsigned 32-bit integer `n`, reverse the order of its 32 bits (bit 0 swaps with bit 31, bit 1 with bit 30, and so on) and return the resulting unsigned 32-bit value.

In languages without unsigned 32-bit integers (such as Java), the input and the answer are signed `int`s holding the same 32 bits; the judge interprets your returned bits as unsigned.
""",
        constraints="- `0 <= n <= 2^32 - 1` (as an unsigned 32-bit value)",
        hints=["Build the answer bit by bit: shift the result left, then append the lowest bit of n and shift n right."],
        editorial="Loop 32 times: `res = (res << 1) | (n & 1)`, `n >>= 1` (use an unsigned shift `>>>` in Java). Masks that swap halves, then bytes, nibbles, pairs and single bits give an O(1) branch-free version.",
        signature=fn("reverseBits", [("n", "uint32")], "uint32"),
        samples=[
            ([1], "The lowest bit moves to the top: 2^31 = 2147483648."),
            ([6], "Bits 1 and 2 move to positions 30 and 29: 2^30 + 2^29 = 1610612736."),
        ],
        hidden=_uint_cases,
        reference='''
class Solution:
    def reverseBits(self, n: int) -> int:
        res = 0
        for _ in range(32):
            res = (res << 1) | (n & 1)
            n >>= 1
        return res
''',
    ),
    problem(
        slug="missing-number",
        title="Missing Number",
        difficulty="EASY",
        topics=["bit-manipulation", "arrays-hashing"],
        tags=["array", "math", "xor"],
        statement="""
The array `nums` has length `n` and holds `n` **distinct** integers, all taken from the range `0..n`. Exactly one number of that range is absent. Return it.

Aim for O(n) time and O(1) extra space.
""",
        constraints="- `n == nums.length`\n- `1 <= n <= 10^4`\n- `0 <= nums[i] <= n`\n- All values are distinct.",
        hints=["The sum of 0..n is known in closed form.", "Alternatively, XOR every index and every value together with n."],
        editorial="XOR all indices `0..n` with all values; every present number cancels, leaving the missing one. Summing `n(n + 1)/2 - sum(nums)` works too. O(n) time, O(1) space.",
        signature=fn("missingNumber", [("nums", "int[]")], "int"),
        samples=[
            ([[4, 2, 0, 1]], "The range is 0..4 and 3 is absent."),
            ([[1]], "The range is 0..1, so 0 is absent."),
        ],
        hidden=lambda rng: [
            [[0]],
            _missing(rng, 2, 2),
            _missing(rng, 10, 0),
            _missing(rng, 100),
            _missing(rng, 1000, 1000),
            _missing(rng, 10000),
            _missing(rng, 10000, 0),
            _missing(rng, 9999),
        ],
        reference='''
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        acc = len(nums)
        for i, x in enumerate(nums):
            acc ^= i ^ x
        return acc
''',
    ),
    problem(
        slug="sum-of-two-integers",
        title="Sum of Two Integers",
        difficulty="MEDIUM",
        topics=["bit-manipulation"],
        tags=["bit-manipulation", "math"],
        statement="""
Return the sum of the integers `a` and `b` **without** using the `+` or `-` operators.

Results follow ordinary 32-bit signed integer arithmetic.
""",
        constraints="- `-1000 <= a, b <= 1000`",
        hints=[
            "XOR adds two numbers while ignoring carries; AND, shifted left by one, gives exactly those carries.",
            "In Python, integers are unbounded: mask to 32 bits while looping, and convert back to a signed value at the end.",
        ],
        editorial="Repeat `a, b = a ^ b, (a & b) << 1` until `b == 0`. In fixed-width languages this terminates within 32 rounds. In Python keep both values masked with `0xFFFFFFFF` and finally map results above `0x7FFFFFFF` back to negatives with `~(a ^ 0xFFFFFFFF)`. O(1) time.",
        signature=fn("getSum", [("a", "int"), ("b", "int")], "int"),
        samples=[
            ([7, -12], "7 + (-12) = -5."),
            ([15, 27], "15 + 27 = 42."),
        ],
        hidden=_get_sum_cases,
        reference='''
class Solution:
    def getSum(self, a: int, b: int) -> int:
        mask = 0xFFFFFFFF
        a &= mask
        b &= mask
        while b:
            a, b = (a ^ b) & mask, ((a & b) << 1) & mask
        return a if a <= 0x7FFFFFFF else ~(a ^ mask)
''',
    ),
    problem(
        slug="reverse-integer",
        title="Reverse Integer",
        difficulty="MEDIUM",
        topics=["bit-manipulation", "math-geometry"],
        tags=["math", "overflow"],
        statement="""
Given a signed 32-bit integer `x`, return the integer whose decimal digits are those of `x` in reverse order, keeping the sign of `x` (trailing zeros of `x` disappear, e.g. `1200` becomes `21`).

If the reversed value falls outside the signed 32-bit range `[-2^31, 2^31 - 1]`, return `0` instead. Assume your environment cannot store 64-bit integers, so detect the overflow before it happens.
""",
        constraints="- `-2^31 <= x <= 2^31 - 1`",
        hints=[
            "Pop the last digit with `% 10` and push it onto the result with `* 10 +`.",
            "Before pushing, check whether `result * 10 + digit` would leave the 32-bit range.",
        ],
        editorial="Work with the digits of `|x|` (or use truncating division/modulo in languages where they keep the sign). Before each step `res = res * 10 + d`, check `res > (2^31 - 1 - d) / 10` (and the symmetric check for negatives); on overflow return 0. O(number of digits) time.",
        signature=fn("reverse", [("x", "int")], "int"),
        samples=[
            ([4560], "Reversing the digits gives 0654, which is 654."),
            ([-809], "The sign stays: -908."),
            ([2000000009], "9000000002 does not fit in 32 bits, so the answer is 0."),
        ],
        hidden=_reverse_int_cases,
        reference='''
class Solution:
    def reverse(self, x: int) -> int:
        sign = -1 if x < 0 else 1
        r = int(str(abs(x))[::-1]) * sign
        return r if -2**31 <= r <= 2**31 - 1 else 0
''',
    ),
]
