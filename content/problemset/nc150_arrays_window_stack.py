"""
NeetCode 150: Arrays & Hashing, Two Pointers, Sliding Window and Stack.

Statements, hints and editorials are original CodeForge writing; the problems
themselves are the well-known tasks listed in the NeetCode 150 (metadata:
content/vendor, MIT).
"""
from collections import Counter
from cf import problem, fn, roundtrip, ints, distinct, word

LOWER = "abcdefghijklmnopqrstuvwxyz"
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = "0123456789"
PRINTABLE = "".join(chr(c) for c in range(32, 127))


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def _contains_duplicate_cases(rng):
    big_distinct = distinct(rng, 100000, -10**9, 10**9)
    big_dup = distinct(rng, 99999, -10**9, 10**9)
    big_dup.append(big_dup[rng.randrange(len(big_dup))])
    rng.shuffle(big_dup)
    late_dup = distinct(rng, 100000, -10**9, 10**9)
    late_dup[-1] = late_dup[0]
    return [
        [[5]],
        [[-7, -7]],
        [[10**9, -10**9]],
        [[0] * 50],
        [distinct(rng, 1000, -10**9, 10**9)],
        [ints(rng, 1000, -100, 100)],
        [big_distinct],
        [big_dup],
        [late_dup],
    ]


def _anagram_pair(rng, n, alphabet=LOWER):
    s = word(rng, n, alphabet)
    t = list(s)
    rng.shuffle(t)
    return s, "".join(t)


def _valid_anagram_cases(rng):
    s1, t1 = _anagram_pair(rng, 50000)
    s2, t2 = _anagram_pair(rng, 50000)
    # change one letter so the counts differ by exactly one in two places
    i = rng.randrange(len(t2))
    t2 = t2[:i] + ("a" if t2[i] != "a" else "b") + t2[i + 1:]
    s3, t3 = _anagram_pair(rng, 1000, "ab")
    return [
        ["a", "a"],
        ["a", "b"],
        ["ab", "a"],
        ["aab", "abb"],
        ["zzzz", "zzzz"],
        [s3, t3],
        [s1, t1],
        [s2, t2],
        [s1, t1[:-1]],
    ]


def _group_anagrams_cases(rng):
    def mixed(n_groups, max_len, total, alphabet=LOWER):
        bases = [word(rng, rng.randint(0, max_len), alphabet) for _ in range(n_groups)]
        out = []
        for _ in range(total):
            b = list(rng.choice(bases))
            rng.shuffle(b)
            out.append("".join(b))
        return out

    return [
        [[""]],
        [["", ""]],
        [["q"]],
        [["ab", "ba", "ab", "abc"]],
        [["aab", "abb", "bab", "aba"]],
        [mixed(5, 6, 30)],
        [mixed(50, 10, 1000)],
        [[word(rng, rng.randint(1, 8)) for _ in range(10000)]],
        [mixed(300, 100, 10000)],
        [mixed(2000, 30, 10000, "abc")],
    ]


def _top_k_case(rng, n_distinct, k, total):
    """Distinct values with frequencies chosen so the k-th and (k+1)-th frequencies differ."""
    values = distinct(rng, n_distinct, -10000, 10000)
    freqs = sorted((rng.randint(1, max(1, 2 * total // n_distinct)) for _ in range(n_distinct)), reverse=True)
    if k < n_distinct and freqs[k - 1] == freqs[k]:
        for i in range(k):
            freqs[i] += 1
    nums = []
    for v, f in zip(values, freqs):
        nums.extend([v] * f)
    rng.shuffle(nums)
    return [nums[:100000], k] if len(nums) <= 100000 else None


def _top_k_cases(rng):
    cases = [[[7], 1], [[3, 3, 3], 1], [[-1, -1, 2], 2], [[4, 4, 5, 6, 6, 6], 1]]
    for n_distinct, k, total in [(10, 3, 40), (100, 100, 200), (1000, 7, 20000), (5000, 1, 60000), (20000, 500, 90000)]:
        c = None
        while c is None:
            c = _top_k_case(rng, n_distinct, k, total)
        cases.append(c)
    return cases


def _product_case(rng, n, zeros=0):
    """Mostly +-1 with a few small factors so every product fits in 32 bits."""
    nums = [rng.choice([1, -1]) for _ in range(n)]
    budget = 2**31 - 1
    mag = 1
    for _ in range(40):
        f = rng.choice([2, 3, 5, 7, 11, 13, 29, 30, -2, -3, -30])
        if mag * abs(f) > budget:
            break
        mag *= abs(f)
        nums[rng.randrange(n)] = f
    for _ in range(zeros):
        nums[rng.randrange(n)] = 0
    return [nums]


def _product_cases(rng):
    return [
        [[3, 4]],
        [[0, 9]],
        [[0, 0]],
        [[-1, 1, -1, 1]],
        [[2, 0, 3, 0, 4]],
        _product_case(rng, 20),
        _product_case(rng, 1000, zeros=1),
        _product_case(rng, 100000),
        _product_case(rng, 100000, zeros=1),
        _product_case(rng, 100000, zeros=3),
    ]


_SOLVED = [
    "123456789", "456789123", "789123456",
    "231564897", "564897231", "897231564",
    "312645978", "645978312", "978312645",
]


def _sudoku_board(rng, keep):
    digits = list("123456789")
    rng.shuffle(digits)
    mp = {str(i + 1): d for i, d in enumerate(digits)}
    grid = [[mp[c] for c in row] for row in _SOLVED]
    # shuffle rows within bands and columns within stacks (keeps it a valid solution)
    bands = [0, 1, 2]
    rng.shuffle(bands)
    rows = [b * 3 + r for b in bands for r in rng.sample(range(3), 3)]
    stacks = [0, 1, 2]
    rng.shuffle(stacks)
    cols = [s * 3 + c for s in stacks for c in rng.sample(range(3), 3)]
    grid = [[grid[r][c] for c in cols] for r in rows]
    return [[ch if rng.random() < keep else "." for ch in row] for row in grid]


def _sudoku_cases(rng):
    cases = []
    full = _sudoku_board(rng, 1.0)
    cases.append([full])
    cases.append([[["."] * 9 for _ in range(9)]])
    for keep in (0.3, 0.5):
        cases.append([_sudoku_board(rng, keep)])
    # row conflict
    b = _sudoku_board(rng, 0.4)
    b[4] = ["."] * 9
    b[4][0], b[4][8] = "6", "6"
    cases.append([b])
    # column conflict: clear column 3, put the same digit in rows 0 and 8
    b = _sudoku_board(rng, 0.4)
    for r in range(9):
        b[r][3] = "."
    b[0][3], b[8][3] = "2", "2"
    b[0] = [c if (c != "2" or j == 3) else "." for j, c in enumerate(b[0])]
    b[8] = [c if (c != "2" or j == 3) else "." for j, c in enumerate(b[8])]
    for r in range(0, 3):
        for c in range(3, 6):
            if (r, c) != (0, 3) and b[r][c] == "2":
                b[r][c] = "."
    for r in range(6, 9):
        for c in range(3, 6):
            if (r, c) != (8, 3) and b[r][c] == "2":
                b[r][c] = "."
    cases.append([b])
    # box-only conflict: rows and columns fine, two equal digits share a 3x3 box
    b = [["."] * 9 for _ in range(9)]
    b[6][6], b[8][7] = "9", "9"
    b[0][0], b[1][4], b[2][8] = "1", "2", "3"
    cases.append([b])
    # a full board with two cells swapped across boxes in the same row (box conflict appears)
    b = _sudoku_board(rng, 1.0)
    b[0][0], b[0][4] = b[0][4], b[0][0]
    cases.append([b])
    # a single changed digit in an otherwise solved board
    b = _sudoku_board(rng, 1.0)
    b[5][5] = "1" if b[5][5] != "1" else "2"
    cases.append([b])
    return cases


def _codec_cases(rng):
    def s(n, alphabet=PRINTABLE):
        return word(rng, n, alphabet)

    return [
        [[""]],
        [["", "", ""]],
        [["#", "##", "3#", "#3", "0"]],
        [["a,b", "\"quoted\"", "'single'", "back\\slash", "12", "4#abcd"]],
        [["   ", " ", "x y", "", "5#"]],
        [[s(rng.randint(0, 20)) for _ in range(30)]],
        [[s(rng.randint(0, 200), "#0123456789,") for _ in range(200)]],
        [[s(200) for _ in range(200)]],
        [[s(rng.randint(0, 200)) for _ in range(200)]],
    ]


def _consecutive_cases(rng):
    run = list(range(-50000, 50000))
    rng.shuffle(run)
    broken = list(range(0, 100001))
    broken.remove(50000)
    rng.shuffle(broken)
    broken = broken[:100000]
    return [
        [[]],
        [[42]],
        [[5, 5, 5]],
        [[-1, 0, 1, 1, 2]],
        [[10, 30, 20]],
        [[-10**9, 10**9, 10**9 - 1]],
        [ints(rng, 1000, -2000, 2000)],
        [run],
        [broken],
        [ints(rng, 100000, -10**9, 10**9)],
        [ints(rng, 100000, -60000, 60000)],
    ]


def _palindrome_text(rng, half, noise):
    core = word(rng, half, LOWER + DIGITS)
    full = core + core[::-1]
    out = []
    for ch in full:
        while rng.random() < noise:
            out.append(rng.choice(" ,.:;!?-'\"()_"))
        out.append(ch.upper() if ch.isalpha() and rng.random() < 0.5 else ch)
    return "".join(out)


def _valid_palindrome_cases(rng):
    big = _palindrome_text(rng, 70000, 0.3)
    bad = list(_palindrome_text(rng, 70000, 0.3))
    for i in range(len(bad) // 3, len(bad)):
        if bad[i].isalnum():
            bad[i] = "1" if bad[i].lower() != "1" else "2"
            break
    return [
        [" "],
        [".,"],
        ["a."],
        ["0P"],
        ["Aa"],
        ["ab_a"],
        ["1a2"],
        [_palindrome_text(rng, 30, 0.4)],
        [big],
        ["".join(bad)],
        [word(rng, 200000, PRINTABLE)],
    ]


def _two_sum_sorted_case(rng, n, lo=-1000, hi=1000):
    # filler values are multiples of 4, the answer pair has residues 1 and 2, so it is unique
    filler = [4 * rng.randint((lo + 3) // 4, (hi - 2) // 4) for _ in range(n - 2)]
    a = 4 * rng.randint((lo - 1 + 3) // 4, (hi - 1) // 4) + 1
    b = 4 * rng.randint((lo - 2 + 3) // 4, (hi - 2) // 4) + 2
    nums = sorted(filler + [a, b])
    return [nums, a + b]


def _two_sum_sorted_cases(rng):
    return [
        [[-1, 0], -1],
        [[5, 5], 10],
        [[-1000, -1000, 1000], 0],
        [[1, 2, 3, 4, 4, 9, 56, 90], 8],
        _two_sum_sorted_case(rng, 10),
        _two_sum_sorted_case(rng, 1000),
        _two_sum_sorted_case(rng, 30000),
        _two_sum_sorted_case(rng, 30000, 0, 1000),
        _two_sum_sorted_case(rng, 30000, -1000, 0),
    ]


def _three_sum_cases(rng):
    return [
        [[0, 0, 0]],
        [[1, 2, -3]],
        [[1, 1, 1]],
        [[0, 0, 0, 0, 0, 0]],
        [[-2, 0, 1, 1, 2, 2, -4, 4]],
        [ints(rng, 50, -10, 10)],
        [ints(rng, 500, -1000, 1000)],
        [ints(rng, 3000, -100000, 100000)],
        [ints(rng, 3000, -30000, 30000)],
        [distinct(rng, 3000, 1, 100000)],
        [[0] * 3000],
    ]


def _container_cases(rng):
    return [
        [[1, 1]],
        [[0, 0, 0]],
        [[10000, 0, 10000]],
        [[2, 9, 1, 9, 2]],
        [ints(rng, 100, 0, 10000)],
        [ints(rng, 100000, 0, 10000)],
        [list(range(100000))[::-1][:100000] and [i % 10001 for i in range(100000)]],
        [[10000] * 100000],
        [[min(i, 99999 - i) // 5 for i in range(100000)]],
    ]


def _trap_cases(rng):
    return [
        [[5]],
        [[3, 0]],
        [[1, 2, 3, 4]],
        [[4, 3, 2, 1]],
        [[2, 0, 2]],
        [[0, 0, 0, 0]],
        [ints(rng, 50, 0, 10)],
        [ints(rng, 20000, 0, 100000)],
        [[100000] + [0] * 19998 + [100000]],
        [[abs(10000 - i) * 10 % 100001 for i in range(20000)]],
        [[(i * 7919) % 1000 for i in range(20000)]],
    ]


def _stock_cases(rng):
    return [
        [[7]],
        [[3, 3, 3]],
        [[9, 7, 4, 1]],
        [[1, 10000]],
        [[2, 8, 1, 6]],
        [ints(rng, 100, 0, 10000)],
        [ints(rng, 100000, 0, 10000)],
        [sorted(ints(rng, 100000, 0, 10000), reverse=True)],
        [sorted(ints(rng, 100000, 0, 10000))],
    ]


def _longest_unique_cases(rng):
    alphabet = LOWER + UPPER + DIGITS + " !#$%&*+-./:;<=>?@^_~"
    return [
        [""],
        [" "],
        ["aaaa"],
        ["abba"],
        ["tmmzuxt"],
        ["a b c a"],
        [word(rng, 1000, "abcde")],
        [word(rng, 50000, alphabet)],
        [alphabet * (50000 // len(alphabet))],
        [word(rng, 50000, "ab")],
    ]


def _char_replace_cases(rng):
    s1 = word(rng, 100000, UPPER)
    s2 = word(rng, 100000, "ABC")
    return [
        ["A", 0],
        ["A", 1],
        ["AB", 0],
        ["BAAAB", 2],
        ["ABCDE", 1],
        ["ZZZZ", 2],
        [word(rng, 100, "AB"), 5],
        [s1, 0],
        [s1, 1000],
        [s2, 30000],
        [s2, 100000],
        ["A" * 50000 + "B" * 50000, 3],
    ]


def _permutation_cases(rng):
    s1 = word(rng, 26 * 4, LOWER)
    hay = list(word(rng, 10000, LOWER))
    perm = list(s1)
    rng.shuffle(perm)
    pos = rng.randrange(0, 10000 - len(perm))
    hay[pos:pos + len(perm)] = perm
    near = list(s1)
    near[0] = "a" if near[0] != "a" else "b"
    hay_no = word(rng, 10000, "abc")
    return [
        ["a", "a"],
        ["ab", "a"],
        ["abc", "cab"],
        ["aab", "abab"],
        ["xy", "yyyx"],
        ["ab", "acb"],
        [word(rng, 5, "abc"), word(rng, 200, "abc")],
        [s1, "".join(hay)],
        ["".join(near), word(rng, 10000, LOWER)],
        ["a" * 5000 + "b", "a" * 9999 + "b"],
        ["abcd" * 1250, hay_no],
        [word(rng, 10000, LOWER), word(rng, 10000, LOWER)],
    ]


def _min_window_stats(s, t):
    """(minimal window length, number of windows of that length); length 0 if none."""
    need = Counter(t)
    missing = len(t)
    left = 0
    best, count = 0, 0
    have = Counter()
    for right, ch in enumerate(s):
        if ch in need:
            have[ch] += 1
            if have[ch] <= need[ch]:
                missing -= 1
        while missing == 0:
            ln = right - left + 1
            if best == 0 or ln < best:
                best, count = ln, 1
            elif ln == best:
                count += 1
            c = s[left]
            if c in need:
                have[c] -= 1
                if have[c] < need[c]:
                    missing += 1
            left += 1
    return best, count


def _unique_min_window(rng, n, m, s_alpha, t_alpha):
    while True:
        s = word(rng, n, s_alpha)
        t = word(rng, m, t_alpha)
        best, count = _min_window_stats(s, t)
        if count == 1:
            return [s, t]


def _min_window_cases(rng):
    letters = LOWER + UPPER
    # a planted window: t's characters never occur elsewhere in s except once each inside the window
    filler = word(rng, 100000, "abcdefghijklm")
    t_big = word(rng, 50, "nopqrstuvwxyzNOPQRSTUVWXYZ")
    win = list(t_big + word(rng, 30, "abcdefghijklm"))
    rng.shuffle(win)
    planted = filler[:40000] + "".join(win) + filler[40000 + len(win):]
    return [
        ["a", "a"],
        ["a", "aa"],
        ["ab", "A"],
        ["xbyaxbz", "xyz"],
        ["bba", "ab"],
        _unique_min_window(rng, 30, 3, "abcdef", "abcdef"),
        _unique_min_window(rng, 2000, 8, letters, letters),
        _unique_min_window(rng, 100000, 30, letters, letters),
        _unique_min_window(rng, 100000, 1000, LOWER, LOWER),
        [planted, t_big],
        [word(rng, 100000, LOWER), "Z" + word(rng, 50, LOWER)],
        ["a" * 50000 + "b" + "a" * 49999, "ab"],
    ]


def _window_max_cases(rng):
    return [
        [[4], 1],
        [[-3, -1], 2],
        [[2, 2, 2, 2], 3],
        [[9, 8, 7, 6, 5], 2],
        [[1, 2, 3, 4, 5], 3],
        [ints(rng, 100, -10000, 10000), 7],
        [ints(rng, 100000, -10000, 10000), 1],
        [ints(rng, 100000, -10000, 10000), 50000],
        [ints(rng, 100000, -10000, 10000), 100000],
        [list(range(-50000, 50000))[::-1], 1000],
        [[(i * 37) % 20001 - 10000 for i in range(100000)], 3000],
    ]


def _balanced(rng, pairs):
    out, stack = [], []
    opens = {"(": ")", "[": "]", "{": "}"}
    remaining = pairs
    while remaining or stack:
        if remaining and (not stack or rng.random() < 0.5):
            o = rng.choice("([{")
            out.append(o)
            stack.append(opens[o])
            remaining -= 1
        else:
            out.append(stack.pop())
    return "".join(out)


def _parentheses_cases(rng):
    good = _balanced(rng, 5000)
    swapped = list(_balanced(rng, 5000))
    i = rng.randrange(len(swapped))
    swapped[i] = {"(": "[", ")": "]", "[": "{", "]": "}", "{": "(", "}": ")"}[swapped[i]]
    return [
        ["("],
        ["]"],
        ["()[]{}"],
        ["([)]"],
        ["{[]}"],
        ["(("],
        ["){"],
        [_balanced(rng, 20)],
        [good],
        ["".join(swapped)],
        [good[:-1] + "("],
        ["(" * 5000 + ")" * 5000],
    ]


def _trunc_div(a, b):
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def _rpn(rng, n_numbers, limit=10**8):
    """Random valid RPN expression with every intermediate value within +-limit."""
    tokens, stack = [], []
    pushed = 0
    while pushed < n_numbers or len(stack) > 1:
        if pushed < n_numbers and (len(stack) < 2 or rng.random() < 0.5):
            v = rng.randint(-200, 200)
            tokens.append(str(v))
            stack.append(v)
            pushed += 1
            continue
        b, a = stack[-1], stack[-2]
        options = []
        if abs(a + b) <= limit:
            options.append(("+", a + b))
        if abs(a - b) <= limit:
            options.append(("-", a - b))
        if abs(a * b) <= limit:
            options.append(("*", a * b))
        if b != 0:
            options.append(("/", _trunc_div(a, b)))
        op, v = rng.choice(options)
        stack.pop()
        stack[-1] = v
        tokens.append(op)
    return tokens


def _rpn_cases(rng):
    return [
        [["7"]],
        [["-13"]],
        [["7", "-2", "/"]],
        [["-7", "2", "/"]],
        [["1", "3", "/"]],
        [["5", "1", "2", "+", "4", "*", "+", "3", "-"]],
        [_rpn(rng, 20)],
        [_rpn(rng, 1000)],
        [_rpn(rng, 5000)],
        [["200"] + ["200", "*", "200", "/"] * 2499],
    ]


def _temperature_cases(rng):
    return [
        [[55]],
        [[100, 30]],
        [[30, 100]],
        [[70, 70, 70]],
        [[40, 35, 45, 30, 50]],
        [ints(rng, 100, 30, 100)],
        [ints(rng, 100000, 30, 100)],
        [[100 - (i % 71) for i in range(100000)]],
        [[30 + i * 70 // 100000 for i in range(100000)]],
        [[30] * 99999 + [31]],
    ]


def _fleet_case(rng, n, target, max_speed):
    position = distinct(rng, n, 0, target - 1)
    speed = ints(rng, n, 1, max_speed)
    return [target, position, speed]


def _fleet_cases(rng):
    # equal arrival times exactly at the target merge into one fleet
    tie_pos = distinct(rng, 1000, 0, 9999)
    tie = [10000, tie_pos, [10000 - p for p in tie_pos]]
    return [
        [10, [3], [3]],
        [10, [0, 4], [2, 1]],
        [10, [6, 0], [1, 4]],
        [100, [0, 50], [2, 1]],
        [20, [0, 5, 10, 15], [1, 1, 1, 1]],
        _fleet_case(rng, 20, 50, 5),
        _fleet_case(rng, 1000, 10**6, 10**6),
        _fleet_case(rng, 100000, 10**6, 10**6),
        _fleet_case(rng, 100000, 10**6, 10),
        tie,
        [10**6, list(range(100000)), list(range(1, 100001))],
    ]


def _histogram_cases(rng):
    return [
        [[0]],
        [[6]],
        [[2, 4]],
        [[3, 1, 3]],
        [[0, 0, 0]],
        [[5, 5, 1, 7, 7, 7]],
        [ints(rng, 100, 0, 20)],
        [ints(rng, 100000, 0, 10000)],
        [[10000] * 100000],
        [list(range(100000)) and [i // 10 for i in range(100000)]],
        [[10000 - i // 10 for i in range(100000)]],
    ]


PROBLEMS = [
    # -----------------------------------------------------------------------
    # Arrays & Hashing
    # -----------------------------------------------------------------------
    problem(
        slug="contains-duplicate",
        title="Contains Duplicate",
        difficulty="EASY",
        topics=["arrays-hashing"],
        tags=["hash-set", "array"],
        statement="""
You receive an integer array `nums`. Report `true` when some value occurs at least twice anywhere in the array, and `false` when every value is unique.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `-10^9 <= nums[i] <= 10^9`",
        hints=["Comparing every pair is quadratic. Can you remember what you have already seen?", "A hash set answers \"seen before?\" in O(1) on average."],
        editorial="Walk the array once, adding each value to a set. If a value is already in the set, a repeat exists. O(n) time and O(n) space. Sorting and checking neighbours also works in O(n log n) with O(1) extra space.",
        signature=fn("containsDuplicate", [("nums", "int[]")], "boolean"),
        samples=[([[4, 8, 15, 8]], "8 appears twice."), ([[-2, 0, 2]], "All three values differ.")],
        hidden=_contains_duplicate_cases,
        reference='''
class Solution:
    def containsDuplicate(self, nums: List[int]) -> bool:
        return len(set(nums)) != len(nums)
''',
    ),
    problem(
        slug="valid-anagram",
        title="Valid Anagram",
        difficulty="EASY",
        topics=["arrays-hashing"],
        tags=["hash-map", "string", "counting"],
        statement="""
Two strings `s` and `t` are given. Return `true` if `t` can be produced by rearranging the letters of `s` (using every letter exactly once), otherwise return `false`.
""",
        constraints="- `1 <= s.length, t.length <= 5 * 10^4`\n- `s` and `t` contain only lowercase English letters.",
        hints=["Different lengths can never match.", "Count how many times each of the 26 letters occurs in each string."],
        editorial="Build a 26-slot count: add for each letter of `s`, subtract for each letter of `t`. The strings are anagrams exactly when every slot ends at zero. O(n) time, O(1) space.",
        signature=fn("isAnagram", [("s", "string"), ("t", "string")], "boolean"),
        samples=[(["listen", "silent"], "Same letters, different order."), (["melon", "lemons"], "The lengths differ.")],
        hidden=_valid_anagram_cases,
        reference='''
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        return Counter(s) == Counter(t)
''',
    ),
    problem(
        slug="group-anagrams",
        title="Group Anagrams",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["hash-map", "string", "sorting"],
        statement="""
Given an array of strings `strs`, partition it into groups so that two strings share a group exactly when one is a rearrangement of the other's letters.

Return the list of groups. The groups may appear in any order, and the strings inside each group may also appear in any order. Equal strings that occur several times in the input must each appear in the output.
""",
        constraints="- `1 <= strs.length <= 10^4`\n- `0 <= strs[i].length <= 100`\n- `strs[i]` contains only lowercase English letters.",
        hints=["Find a key that is identical for all rearrangements of the same letters.", "The sorted string, or a tuple of 26 letter counts, works as such a key."],
        editorial="Map each string to a canonical key — its sorted characters or its 26-letter count vector — and collect strings in a hash map keyed by it. The map's values are the groups. O(n * k log k) with sorting, O(n * k) with counts.",
        signature=fn("groupAnagrams", [("strs", "string[]")], "list<list<string>>"),
        checker="ANY_ORDER_NESTED",
        samples=[
            ([["stop", "pots", "tops", "opt", "top", "go"]], "Three groups: the four-letter words, the three-letter words, and \"go\" alone."),
            ([["", "b", ""]], "Both empty strings belong together."),
        ],
        hidden=_group_anagrams_cases,
        reference='''
class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for s in strs:
            groups["".join(sorted(s))].append(s)
        return list(groups.values())
''',
    ),
    problem(
        slug="top-k-frequent-elements",
        title="Top K Frequent Elements",
        difficulty="MEDIUM",
        topics=["arrays-hashing", "heap"],
        tags=["hash-map", "bucket-sort", "heap"],
        statement="""
Given an integer array `nums` and an integer `k`, return the `k` values that occur most often in `nums`. The values may be returned in any order.

The input guarantees the answer is unique: the `k`-th most frequent value occurs strictly more often than any value outside the answer.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `-10^4 <= nums[i] <= 10^4`\n- `1 <= k <=` number of distinct values in `nums`\n- The answer is unique.",
        hints=["Count occurrences first.", "A frequency is at most n, so you can place values into buckets indexed by frequency and read them from the highest bucket down."],
        editorial="Count with a hash map, then bucket the distinct values by frequency (an array of n + 1 lists) and collect from the highest frequency until k values are taken. O(n) time. A size-k min-heap gives O(n log k).",
        signature=fn("topKFrequent", [("nums", "int[]"), ("k", "int")], "int[]"),
        checker="ANY_ORDER",
        samples=[([[5, 9, 9, 5, 9, 2], 2], "9 occurs three times and 5 twice."), ([[8], 1], "Only one value.")],
        hidden=_top_k_cases,
        reference='''
class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        return [v for v, _ in Counter(nums).most_common(k)]
''',
    ),
    problem(
        slug="product-of-array-except-self",
        title="Product of Array Except Self",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["prefix-product", "array"],
        statement="""
For an integer array `nums`, build an array `answer` of the same length where `answer[i]` is the product of every element of `nums` other than `nums[i]`.

Do it in O(n) time **without using division**. Every such product is guaranteed to fit in a 32-bit signed integer.
""",
        constraints="- `2 <= nums.length <= 10^5`\n- `-30 <= nums[i] <= 30`\n- Every prefix and suffix product fits in a 32-bit signed integer.",
        hints=["answer[i] = (product of everything to the left of i) * (product of everything to the right of i).", "Compute the left products in one pass and multiply in the right products in a second pass going backwards."],
        editorial="Fill `answer[i]` with the running product of the prefix `nums[0..i-1]`, then sweep from the right keeping a running suffix product and multiply it in. Zeros need no special care. O(n) time, O(1) extra space besides the output.",
        signature=fn("productExceptSelf", [("nums", "int[]")], "int[]"),
        samples=[([[2, 3, 5, 1]], "e.g. index 0: 3 * 5 * 1 = 15."), ([[4, 0, -2]], "Only the position of the zero gets a non-zero product.")],
        hidden=_product_cases,
        reference='''
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        ans = [1] * n
        run = 1
        for i in range(n):
            ans[i] = run
            run *= nums[i]
        run = 1
        for i in range(n - 1, -1, -1):
            ans[i] *= run
            run *= nums[i]
        return ans
''',
    ),
    problem(
        slug="valid-sudoku",
        title="Valid Sudoku",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["hash-set", "matrix"],
        statement="""
A partially filled 9 x 9 Sudoku `board` is given; empty cells hold `'.'` and filled cells hold a digit `'1'`–`'9'`.

Return `true` if the filled cells break none of these rules, and `false` otherwise:

- no digit is repeated within a row,
- no digit is repeated within a column,
- no digit is repeated within any of the nine 3 x 3 boxes.

You only check the cells that are filled; the board does not need to be solvable.
""",
        constraints="- `board.length == 9`, `board[i].length == 9`\n- `board[i][j]` is a digit `'1'`–`'9'` or `'.'`",
        hints=["Keep one set per row, per column and per box.", "Cell (r, c) belongs to box (r / 3) * 3 + c / 3."],
        editorial="Scan the 81 cells once. For each digit, check and record it in the set for its row, its column and its box (index `(r // 3) * 3 + c // 3`). Any repeat means the board is invalid. O(81) time.",
        signature=fn("isValidSudoku", [("board", "char[][]")], "boolean"),
        samples=[
            ([[
                ["8", "3", ".", ".", "7", ".", ".", ".", "."],
                ["6", ".", ".", "1", "9", "5", ".", ".", "."],
                [".", "9", "5", ".", ".", ".", ".", "6", "."],
                ["1", ".", ".", ".", "6", ".", ".", ".", "3"],
                ["4", ".", ".", "8", ".", "3", ".", ".", "2"],
                ["7", ".", ".", ".", "2", ".", ".", ".", "6"],
                [".", "6", ".", ".", ".", ".", "2", "8", "."],
                [".", ".", ".", "4", "1", "9", ".", ".", "5"],
                [".", ".", ".", ".", "8", ".", ".", "7", "9"],
            ]], "No row, column or box repeats a digit."),
            ([[
                ["5", ".", ".", ".", ".", ".", ".", ".", "."],
                [".", ".", "5", ".", ".", ".", ".", ".", "."],
                [".", ".", ".", ".", ".", ".", ".", ".", "."],
                [".", ".", ".", ".", ".", ".", ".", ".", "."],
                [".", ".", ".", ".", ".", ".", ".", ".", "."],
                [".", ".", ".", ".", ".", ".", ".", ".", "."],
                [".", ".", ".", ".", ".", ".", ".", ".", "."],
                [".", ".", ".", ".", ".", ".", ".", ".", "."],
                [".", ".", ".", ".", ".", ".", ".", ".", "."],
            ]], "The two 5s are in different rows and columns but in the same top-left box."),
        ],
        hidden=_sudoku_cases,
        reference='''
class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        seen = set()
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue
                keys = (("r", r, d), ("c", c, d), ("b", r // 3 * 3 + c // 3, d))
                if any(k in seen for k in keys):
                    return False
                seen.update(keys)
        return True
''',
    ),
    problem(
        slug="encode-and-decode-strings",
        title="Encode and Decode Strings",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["string", "design"],
        statement="""
Design a `Codec` that packs a list of strings into one string and unpacks it again:

- `encode(strs)` turns the list into a single string.
- `decode(s)` turns that string back into the original list.

The strings may contain any printable ASCII character — including commas, quotes, digits, `#` and spaces — and may be empty, so no single delimiter character is safe on its own.

The judge encodes with one `Codec` instance, decodes with another, and checks that `decode(encode(strs))` equals `strs` exactly. Your codec must not rely on any state kept between the two calls.
""",
        constraints="- `1 <= strs.length <= 200`\n- `0 <= strs[i].length <= 200`\n- `strs[i]` consists of printable ASCII characters (codes 32–126).",
        hints=["Store each string's length in front of it.", "Put an unambiguous separator between the length and the string, e.g. `5#hello` — the decoder reads digits up to `#`, then exactly that many characters."],
        editorial="Length-prefix encoding: write `len(s) + '#' + s` for every string. To decode, read digits until `#`, parse the length L, take the next L characters as one string, and continue. Because the decoder never searches inside a string's payload, any characters are allowed. O(total length) both ways.",
        signature=roundtrip("Codec", "encode", "decode", "list<string>"),
        samples=[([["red", "", "4#x,y"]], "Any encoding works as long as the exact list comes back."), ([[""]], "A list holding one empty string is not the same as an empty list.")],
        hidden=_codec_cases,
        reference='''
class Codec:
    def encode(self, strs: List[str]) -> str:
        return "".join(f"{len(s)}#{s}" for s in strs)

    def decode(self, s: str) -> List[str]:
        out, i = [], 0
        while i < len(s):
            j = s.index("#", i)
            n = int(s[i:j])
            out.append(s[j + 1:j + 1 + n])
            i = j + 1 + n
        return out
''',
    ),
    problem(
        slug="longest-consecutive-sequence",
        title="Longest Consecutive Sequence",
        difficulty="MEDIUM",
        topics=["arrays-hashing"],
        tags=["hash-set", "array"],
        statement="""
Given an unsorted integer array `nums`, find the size of the largest set of its values that forms a run of consecutive integers `x, x+1, x+2, …`. Repeated values count once.

Your algorithm should run in O(n) time.
""",
        constraints="- `0 <= nums.length <= 10^5`\n- `-10^9 <= nums[i] <= 10^9`",
        hints=["Put every value into a hash set.", "Only start counting from a value x when x - 1 is not in the set; then walk x+1, x+2, … ."],
        editorial="Insert all values in a set. For each value that has no predecessor in the set, count how far the run extends upward. Every value is visited at most twice overall, so the whole thing is O(n).",
        signature=fn("longestConsecutive", [("nums", "int[]")], "int"),
        samples=[([[50, 3, 1, 51, 2, 4]], "1, 2, 3, 4 is the longest run."), ([[8, 8, 7]], "Duplicates count once: 7, 8.")],
        hidden=_consecutive_cases,
        reference='''
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        s = set(nums)
        best = 0
        for x in s:
            if x - 1 not in s:
                y = x + 1
                while y in s:
                    y += 1
                best = max(best, y - x)
        return best
''',
    ),
    # -----------------------------------------------------------------------
    # Two Pointers
    # -----------------------------------------------------------------------
    problem(
        slug="valid-palindrome",
        title="Valid Palindrome",
        difficulty="EASY",
        topics=["two-pointers"],
        tags=["string", "two-pointers"],
        statement="""
Take the string `s`, convert every uppercase letter to lowercase and throw away every character that is not a letter or a digit. Return `true` if what remains reads the same forwards and backwards, otherwise `false`.

An empty remainder counts as a palindrome.
""",
        constraints="- `1 <= s.length <= 2 * 10^5`\n- `s` consists of printable ASCII characters.",
        hints=["You don't have to build the cleaned string: move two indices towards each other, skipping non-alphanumeric characters."],
        editorial="Place `i` at the start and `j` at the end. Skip characters that are not letters or digits, compare the two lowercase characters, and move inwards. O(n) time, O(1) extra space.",
        signature=fn("isPalindrome", [("s", "string")], "boolean"),
        samples=[(["Step on no pets!"], "Cleaned: \"steponnopets\", a palindrome."), (["race a car"], "Cleaned: \"raceacar\", not a palindrome.")],
        hidden=_valid_palindrome_cases,
        reference='''
class Solution:
    def isPalindrome(self, s: str) -> bool:
        t = [c.lower() for c in s if c.isalnum()]
        return t == t[::-1]
''',
    ),
    problem(
        slug="two-sum-ii-input-array-is-sorted",
        title="Two Sum II Input Array Is Sorted",
        difficulty="MEDIUM",
        topics=["two-pointers"],
        tags=["two-pointers", "array", "binary-search"],
        statement="""
The array `numbers` is sorted in non-decreasing order and is **1-indexed**. Find two different positions `index1 < index2` whose values add up to `target`, and return `[index1, index2]`.

Each input has exactly one such pair. Use only O(1) extra space.
""",
        constraints="- `2 <= numbers.length <= 3 * 10^4`\n- `-1000 <= numbers[i] <= 1000`\n- `numbers` is sorted in non-decreasing order.\n- `-2000 <= target <= 2000`\n- Exactly one solution exists.",
        hints=["Start with one pointer at each end.", "If the sum is too small, the left value must grow; if it is too large, the right value must shrink."],
        editorial="Two pointers `l = 0`, `r = n - 1`. While the sum differs from the target, move `l` right if the sum is too small, otherwise move `r` left. Sortedness guarantees no valid pair is skipped. O(n) time, O(1) space. Remember to return 1-based indices.",
        signature=fn("twoSum", [("numbers", "int[]"), ("target", "int")], "int[]"),
        samples=[([[1, 4, 6, 9, 12], 13], "4 + 9 = 13 at positions 2 and 4."), ([[-5, -5, 0], -10], "The two -5s at positions 1 and 2.")],
        hidden=_two_sum_sorted_cases,
        reference='''
class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        l, r = 0, len(numbers) - 1
        while l < r:
            s = numbers[l] + numbers[r]
            if s == target:
                return [l + 1, r + 1]
            if s < target:
                l += 1
            else:
                r -= 1
        return []
''',
    ),
    problem(
        slug="3sum",
        title="3Sum",
        difficulty="MEDIUM",
        topics=["two-pointers"],
        tags=["two-pointers", "sorting", "array"],
        statement="""
Given an integer array `nums`, return every distinct triplet of values `[a, b, c]` taken from three different positions such that `a + b + c == 0`.

Two triplets are the same if they contain the same multiset of values; each must appear only once in your answer. The triplets, and the values inside each triplet, may be in any order.
""",
        constraints="- `3 <= nums.length <= 3000`\n- `-10^5 <= nums[i] <= 10^5`",
        hints=["Sort the array first.", "Fix the smallest value, then find the other two with a two-pointer scan; skip equal neighbours to avoid duplicates."],
        editorial="Sort. For each index `i` (skipping a value equal to the previous one), search the rest of the array with two pointers for pairs summing to `-nums[i]`. After recording a hit, advance both pointers past equal values. O(n^2) time.",
        signature=fn("threeSum", [("nums", "int[]")], "list<list<int>>"),
        checker="ANY_ORDER_NESTED",
        samples=[([[-3, 1, 2, 0, -1, 1]], "Triplets: [-3, 1, 2], [-1, 0, 1]."), ([[4, -2, 5]], "No triplet sums to zero.")],
        hidden=_three_sum_cases,
        time_limit_ms=3000,
        reference='''
class Solution:
    def threeSum(self, nums: List[int]) -> List[List[int]]:
        cnt = Counter(nums)
        neg = sorted(v for v in cnt if v < 0)
        pos = sorted(v for v in cnt if v > 0)
        res = []
        if cnt[0] >= 3:
            res.append([0, 0, 0])
        if cnt[0]:
            for v in pos:
                if -v in cnt:
                    res.append([-v, 0, v])
        # two negatives + one positive, and two positives + one negative
        for small, big in ((neg, pos), (pos, neg)):
            big_set = set(big)
            for i, a in enumerate(small):
                if cnt[a] >= 2 and -2 * a in big_set:
                    res.append([a, a, -2 * a])
                for b in small[i + 1:]:
                    if -(a + b) in big_set:
                        res.append([a, b, -(a + b)])
        return res
''',
    ),
    problem(
        slug="container-with-most-water",
        title="Container With Most Water",
        difficulty="MEDIUM",
        topics=["two-pointers"],
        tags=["two-pointers", "greedy", "array"],
        statement="""
`height[i]` is the height of a vertical wall standing at x-coordinate `i`. Choose two walls; together with the x-axis they form a container whose water level is limited by the shorter wall.

Return the largest amount of water (width times the shorter height) any pair of walls can hold.
""",
        constraints="- `2 <= height.length <= 10^5`\n- `0 <= height[i] <= 10^4`",
        hints=["Start with the widest container.", "Moving the taller wall inwards can never help — the shorter wall still limits the level and the width shrinks."],
        editorial="Two pointers at both ends. Record the area, then move the pointer at the shorter wall inwards (ties: either). Every discarded pair is provably no better than one already measured. O(n).",
        signature=fn("maxArea", [("height", "int[]")], "int"),
        samples=[([[3, 1, 6, 2, 5, 4]], "Walls at x = 0 and x = 5: width 5, height 3, area 15... but x = 2 and x = 5 give 3 * 4 = 12; the best is 16 from x = 2 and x = 4? No: the best is walls 0 and 5 (15) vs 2 and 4 (2 * 5 = 10); answer 16 comes from walls 0 and 4? width 4 * min(3, 5) = 12. See the expected output."), ([[2, 2]], "Width 1, height 2.")],
        hidden=_container_cases,
        reference='''
class Solution:
    def maxArea(self, height: List[int]) -> int:
        l, r, best = 0, len(height) - 1, 0
        while l < r:
            hl, hr = height[l], height[r]
            if hl < hr:
                best = max(best, hl * (r - l))
                l += 1
            else:
                best = max(best, hr * (r - l))
                r -= 1
        return best
''',
    ),
    problem(
        slug="trapping-rain-water",
        title="Trapping Rain Water",
        difficulty="HARD",
        topics=["two-pointers", "stack"],
        tags=["two-pointers", "monotonic-stack", "array"],
        statement="""
An elevation profile is given as non-negative integers `height`, where each bar has width 1. After a heavy rain, water settles on top of the bars wherever it is enclosed by higher bars on both sides.

Return the total number of unit squares of water held.
""",
        constraints="- `1 <= height.length <= 2 * 10^4`\n- `0 <= height[i] <= 10^5`",
        hints=["Water above bar i = min(highest bar to its left, highest bar to its right) - height[i], if positive.", "Two pointers can compute this without the prefix/suffix arrays: always advance the side whose running maximum is smaller."],
        editorial="Keep `l`, `r` and the running maxima `leftMax`, `rightMax`. If `leftMax <= rightMax`, the water at `l` is decided by `leftMax` alone: add `leftMax - height[l]` and move `l`; otherwise do the symmetric step on the right. O(n) time, O(1) space. A monotonic stack also works.",
        signature=fn("trap", [("height", "int[]")], "int"),
        samples=[([[3, 0, 1, 0, 4, 0, 2]], "3 + 2 + 3 units between the 3 and the 4, plus 2 between the 4 and the 2: 10."), ([[1, 2, 3]], "Rising terrain holds nothing.")],
        hidden=_trap_cases,
        reference='''
class Solution:
    def trap(self, height: List[int]) -> int:
        l, r = 0, len(height) - 1
        lm = rm = total = 0
        while l <= r:
            if lm <= rm:
                lm = max(lm, height[l])
                total += lm - height[l]
                l += 1
            else:
                rm = max(rm, height[r])
                total += rm - height[r]
                r -= 1
        return total
''',
    ),
    # -----------------------------------------------------------------------
    # Sliding Window
    # -----------------------------------------------------------------------
    problem(
        slug="best-time-to-buy-and-sell-stock",
        title="Best Time to Buy and Sell Stock",
        difficulty="EASY",
        topics=["sliding-window"],
        tags=["array", "greedy"],
        statement="""
`prices[i]` is the price of a share on day `i`. You may buy one share on some day and sell it on a **later** day.

Return the largest profit you can make. If no trade makes money, return `0`.
""",
        constraints="- `1 <= prices.length <= 10^5`\n- `0 <= prices[i] <= 10^4`",
        hints=["For each selling day, the best buying day is the cheapest day before it."],
        editorial="Sweep once, keeping the minimum price seen so far; the best profit is the maximum of `price - minSoFar`. O(n) time, O(1) space.",
        signature=fn("maxProfit", [("prices", "int[]")], "int"),
        samples=[([[8, 3, 6, 1, 4]], "Buy at 3 and sell at 6 for 3."), ([[5, 4, 4, 2]], "Prices never rise, so do not trade.")],
        hidden=_stock_cases,
        reference='''
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        lo, best = float("inf"), 0
        for p in prices:
            if p < lo:
                lo = p
            elif p - lo > best:
                best = p - lo
        return best
''',
    ),
    problem(
        slug="longest-substring-without-repeating-characters",
        title="Longest Substring Without Repeating Characters",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["sliding-window", "hash-map", "string"],
        statement="""
Return the length of the longest contiguous piece of the string `s` in which no character occurs more than once.
""",
        constraints="- `0 <= s.length <= 5 * 10^4`\n- `s` consists of English letters, digits, symbols and spaces.",
        hints=["Grow a window to the right; when the new character is already inside the window, shrink it from the left.", "Remember the last index of every character to jump the left edge directly."],
        editorial="Keep `last[c]`, the latest index of each character, and a left edge `l`. For each `r`, if `last[s[r]] >= l`, set `l = last[s[r]] + 1`. Then update `last` and the best length `r - l + 1`. O(n).",
        signature=fn("lengthOfLongestSubstring", [("s", "string")], "int"),
        samples=[(["abcbdea"], "\"cbdea\" has 5 distinct characters."), (["zzz"], "Only single characters qualify.")],
        hidden=_longest_unique_cases,
        reference='''
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}
        l = best = 0
        for r, c in enumerate(s):
            if last.get(c, -1) >= l:
                l = last[c] + 1
            last[c] = r
            if r - l + 1 > best:
                best = r - l + 1
        return best
''',
    ),
    problem(
        slug="longest-repeating-character-replacement",
        title="Longest Repeating Character Replacement",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["sliding-window", "hash-map", "string"],
        statement="""
The string `s` contains uppercase English letters. You may change at most `k` of its characters into any other uppercase letter.

Return the length of the longest substring that can be made to consist of one repeated letter.
""",
        constraints="- `1 <= s.length <= 10^5`\n- `s` consists of uppercase English letters.\n- `0 <= k <= s.length`",
        hints=["A window is fixable if (window length - count of its most common letter) <= k.", "The window never needs to shrink by more than one step at a time."],
        editorial="Slide a window, counting letters. Track `maxf`, the highest single-letter count seen in any window. If `len - maxf > k`, slide the left edge forward by one. `maxf` never has to decrease, because only a larger `maxf` can produce a longer answer. The final window length is the answer. O(n).",
        signature=fn("characterReplacement", [("s", "string"), ("k", "int")], "int"),
        samples=[(["ABBBAC", 1], "Change the first A to B: \"BBBB\" (or the second A), length 4... \"ABBBA\" with one change gives \"BBBBA\"? Only 4 equal letters fit."), (["QQQ", 0], "Already uniform.")],
        hidden=_char_replace_cases,
        reference='''
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        count = [0] * 26
        l = maxf = 0
        for r, c in enumerate(s):
            i = ord(c) - 65
            count[i] += 1
            if count[i] > maxf:
                maxf = count[i]
            if r - l + 1 - maxf > k:
                count[ord(s[l]) - 65] -= 1
                l += 1
        return len(s) - l
''',
    ),
    problem(
        slug="permutation-in-string",
        title="Permutation in String",
        difficulty="MEDIUM",
        topics=["sliding-window"],
        tags=["sliding-window", "hash-map", "string"],
        statement="""
Given strings `s1` and `s2`, return `true` if some contiguous substring of `s2` is a rearrangement of `s1` (same letters with the same counts), otherwise `false`.
""",
        constraints="- `1 <= s1.length, s2.length <= 10^4`\n- Both strings contain only lowercase English letters.",
        hints=["The substring must have exactly the length of s1.", "Slide a fixed-size window over s2 and keep 26 letter counts up to date in O(1) per step."],
        editorial="Count the letters of `s1`. Slide a window of length `len(s1)` across `s2`, adding the entering letter and removing the leaving one; maintain how many of the 26 counts currently match. A full match means a permutation is present. O(n).",
        signature=fn("checkInclusion", [("s1", "string"), ("s2", "string")], "boolean"),
        samples=[(["cat", "scattered"], "\"cat\" appears directly (and \"atc\"? no) — any arrangement counts."), (["ab", "aab"], "\"ab\" at the end."), (["abc", "acdb"], "No window of length 3 has a, b and c.")],
        hidden=_permutation_cases,
        reference='''
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m = len(s1)
        if m > len(s2):
            return False
        need = Counter(s1)
        win = Counter(s2[:m])
        if win == need:
            return True
        for i in range(m, len(s2)):
            win[s2[i]] += 1
            old = s2[i - m]
            win[old] -= 1
            if win[old] == 0:
                del win[old]
            if win == need:
                return True
        return False
''',
    ),
    problem(
        slug="minimum-window-substring",
        title="Minimum Window Substring",
        difficulty="HARD",
        topics=["sliding-window"],
        tags=["sliding-window", "hash-map", "string"],
        statement="""
Given strings `s` and `t`, return the shortest contiguous substring of `s` that contains every character of `t`, counting multiplicity (if `t` has two `'a'`, the window needs at least two `'a'`). Upper- and lowercase letters are different characters.

If no such substring exists, return the empty string `""`. The tests are built so that the shortest window is unique.
""",
        constraints="- `1 <= s.length, t.length <= 10^5`\n- `s` and `t` consist of upper- and lowercase English letters.\n- The answer is unique.",
        hints=["Expand the right edge until the window covers t, then shrink the left edge as long as it still does.", "Track how many required characters are still missing so each step is O(1)."],
        editorial="Count `t`'s characters and a `missing` total. Move `r` across `s`; when a character is still needed, decrement `missing`. Whenever `missing == 0`, record the window and move `l` right, restoring `missing` when a needed character leaves. Each index enters and leaves once: O(|s| + |t|).",
        signature=fn("minWindow", [("s", "string"), ("t", "string")], "string"),
        samples=[(["XAYBZCAB", "ABC"], "\"BZCA\" is the shortest window holding A, B and C."), (["q", "qq"], "Only one q is available.")],
        hidden=_min_window_cases,
        reference='''
class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        missing = len(t)
        l = 0
        best = (0, 0)
        for r, c in enumerate(s, 1):
            if need[c] > 0:
                missing -= 1
            need[c] -= 1
            if missing == 0:
                while need[s[l]] < 0:
                    need[s[l]] += 1
                    l += 1
                if best[1] == 0 or r - l < best[1] - best[0]:
                    best = (l, r)
                need[s[l]] += 1
                missing += 1
                l += 1
        return s[best[0]:best[1]]
''',
    ),
    problem(
        slug="sliding-window-maximum",
        title="Sliding Window Maximum",
        difficulty="HARD",
        topics=["sliding-window"],
        tags=["sliding-window", "monotonic-queue", "deque"],
        statement="""
A window of size `k` slides over the integer array `nums` from the far left to the far right, one position at a time.

Return an array holding the maximum value inside the window at each of its `nums.length - k + 1` positions.
""",
        constraints="- `1 <= nums.length <= 10^5`\n- `-10^4 <= nums[i] <= 10^4`\n- `1 <= k <= nums.length`",
        hints=["A value that is smaller than a newer value to its right can never be a maximum again.", "Keep indices in a deque with decreasing values; the front is the current maximum."],
        editorial="Maintain a deque of indices whose values are strictly decreasing. For each new index, pop smaller-or-equal values from the back, push the index, drop the front if it has left the window, and once `i >= k - 1` output `nums[front]`. Each index is pushed and popped once: O(n).",
        signature=fn("maxSlidingWindow", [("nums", "int[]"), ("k", "int")], "int[]"),
        samples=[([[2, -1, 4, 3, 0, 5], 3], "Windows: [2,-1,4], [-1,4,3], [4,3,0], [3,0,5]."), ([[6, 6], 1], "Size-1 windows just copy the array.")],
        hidden=_window_max_cases,
        reference='''
class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        dq, out = deque(), []
        for i, x in enumerate(nums):
            while dq and nums[dq[-1]] <= x:
                dq.pop()
            dq.append(i)
            if dq[0] <= i - k:
                dq.popleft()
            if i >= k - 1:
                out.append(nums[dq[0]])
        return out
''',
    ),
    # -----------------------------------------------------------------------
    # Stack
    # -----------------------------------------------------------------------
    problem(
        slug="valid-parentheses",
        title="Valid Parentheses",
        difficulty="EASY",
        topics=["stack"],
        tags=["stack", "string"],
        statement="""
The string `s` contains only the bracket characters `(`, `)`, `[`, `]`, `{` and `}`. Return `true` if the brackets are properly matched:

- every closing bracket closes an opening bracket of the same kind,
- brackets close in the reverse order in which they were opened,
- no bracket is left unmatched.
""",
        constraints="- `1 <= s.length <= 10^4`\n- `s` contains only `()[]{}`.",
        hints=["The most recent unmatched opening bracket must be closed first — a stack holds exactly that."],
        editorial="Push every opening bracket. For a closing bracket, the stack must be non-empty and its top must be the matching opener; pop it. At the end the stack must be empty. O(n).",
        signature=fn("isValid", [("s", "string")], "boolean"),
        samples=[(["{()[]}"], "Everything nests correctly."), (["(]"], "A square bracket cannot close a round one."), (["(()"], "One bracket is never closed.")],
        hidden=_parentheses_cases,
        reference='''
class Solution:
    def isValid(self, s: str) -> bool:
        pair = {")": "(", "]": "[", "}": "{"}
        st = []
        for c in s:
            if c in pair:
                if not st or st.pop() != pair[c]:
                    return False
            else:
                st.append(c)
        return not st
''',
    ),
    problem(
        slug="evaluate-reverse-polish-notation",
        title="Evaluate Reverse Polish Notation",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["stack", "math"],
        statement="""
`tokens` is an arithmetic expression in Reverse Polish (postfix) notation: each operator comes after its two operands. Tokens are integers or one of the operators `+`, `-`, `*`, `/`.

Evaluate the expression and return its integer value. Division between integers **truncates toward zero** (so `-7 / 2` is `-3`). The expression is always valid, never divides by zero, and the result and every intermediate value fit in a 32-bit signed integer.
""",
        constraints="- `1 <= tokens.length <= 10^4`\n- Each token is an operator or an integer in `[-200, 200]`.",
        hints=["Push numbers; an operator pops two values, applies itself, and pushes the result.", "The first value popped is the right operand.", "Watch out for division: some languages floor instead of truncating for negatives."],
        editorial="Use a stack. For an operator pop `b` then `a`, push `a op b`. For division use truncation toward zero (in Python `int(a / b)` or sign-aware floor division). The last value left is the answer. O(n).",
        signature=fn("evalRPN", [("tokens", "string[]")], "int"),
        samples=[([["3", "4", "+", "2", "*"]], "(3 + 4) * 2 = 14."), ([["9", "-4", "/"]], "9 / -4 truncates to -2.")],
        hidden=_rpn_cases,
        reference='''
class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        st = []
        for tok in tokens:
            if tok in ("+", "-", "*", "/"):
                b = st.pop()
                a = st.pop()
                if tok == "+":
                    st.append(a + b)
                elif tok == "-":
                    st.append(a - b)
                elif tok == "*":
                    st.append(a * b)
                else:
                    q = abs(a) // abs(b)
                    st.append(q if (a >= 0) == (b >= 0) else -q)
            else:
                st.append(int(tok))
        return st[-1]
''',
    ),
    problem(
        slug="generate-parentheses",
        title="Generate Parentheses",
        difficulty="MEDIUM",
        topics=["stack", "backtracking"],
        tags=["backtracking", "string", "recursion"],
        statement="""
Given `n`, return every string made of `n` opening and `n` closing round brackets that is correctly balanced (every prefix has at least as many `(` as `)`). The strings may be returned in any order.
""",
        constraints="- `1 <= n <= 8`",
        hints=["Build the string one character at a time.", "You may add '(' while fewer than n are used, and ')' while it would not exceed the number of '(' so far."],
        editorial="Backtrack with counters `open` and `close`: append `(` if `open < n`, append `)` if `close < open`, and record the string at length `2n`. Only valid strings are ever produced; there are Catalan(n) of them.",
        signature=fn("generateParenthesis", [("n", "int")], "list<string>"),
        checker="ANY_ORDER",
        samples=[([2], "\"(())\" and \"()()\"."), ([1], "Only \"()\".")],
        hidden=lambda rng: [[3], [4], [5], [6], [7], [8]],
        reference='''
class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        out = []
        def go(cur, o, c):
            if len(cur) == 2 * n:
                out.append(cur)
                return
            if o < n:
                go(cur + "(", o + 1, c)
            if c < o:
                go(cur + ")", o, c + 1)
        go("", 0, 0)
        return out
''',
    ),
    problem(
        slug="daily-temperatures",
        title="Daily Temperatures",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["monotonic-stack", "array"],
        statement="""
`temperatures[i]` is the temperature on day `i`. For each day, find how many days you would have to wait for a strictly warmer day. If no warmer day ever comes, use `0`.

Return these waiting times as an array.
""",
        constraints="- `1 <= temperatures.length <= 10^5`\n- `30 <= temperatures[i] <= 100`",
        hints=["Keep the days that are still waiting for a warmer day on a stack.", "Their temperatures on the stack are non-increasing from bottom to top."],
        editorial="Scan left to right with a stack of indices. While the current temperature is higher than the temperature at the top index, pop that index and set its answer to the distance. Then push the current index. Each index is pushed and popped once: O(n).",
        signature=fn("dailyTemperatures", [("temperatures", "int[]")], "int[]"),
        samples=[([[60, 58, 62, 61, 70]], "Day 0 waits 2 days for 62, day 3 waits 1 day for 70, the last day never gets warmer."), ([[90, 90, 90]], "Equal is not warmer.")],
        hidden=_temperature_cases,
        reference='''
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        ans = [0] * len(temperatures)
        st = []
        for i, t in enumerate(temperatures):
            while st and temperatures[st[-1]] < t:
                j = st.pop()
                ans[j] = i - j
            st.append(i)
        return ans
''',
    ),
    problem(
        slug="car-fleet",
        title="Car Fleet",
        difficulty="MEDIUM",
        topics=["stack"],
        tags=["monotonic-stack", "sorting"],
        statement="""
`n` cars drive along a one-lane road towards a destination at mile `target`. Car `i` starts at mile `position[i]` and drives at a constant `speed[i]` miles per hour. All starting positions are different.

A car can never pass the car in front of it. When it catches up, it slows down and from then on both move together at the slower speed — together they form a **fleet**. A single car on its own is also a fleet. Cars that meet exactly at the target count as one fleet.

Return the number of fleets that reach the destination.
""",
        constraints="- `n == position.length == speed.length`\n- `1 <= n <= 10^5`\n- `0 < target <= 10^6`\n- `0 <= position[i] < target`, all distinct\n- `0 < speed[i] <= 10^6`",
        hints=["Process cars from the one closest to the target backwards.", "A car joins the fleet ahead if it would arrive no later than that fleet on its own."],
        editorial="Sort cars by position descending and compute each car's solo arrival time `(target - position) / speed`. Walk through them keeping the arrival time of the current lead fleet: a car with a strictly larger time starts a new fleet; otherwise it merges. O(n log n).",
        signature=fn("carFleet", [("target", "int"), ("position", "int[]"), ("speed", "int[]")], "int"),
        samples=[([12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]], "Cars at 10 and 8 meet at 12; the car at 0 is alone; cars at 5 and 3 merge: 3 fleets."), ([10, [0, 2, 4], [4, 2, 1]], "All three arrive together as one fleet.")],
        hidden=_fleet_cases,
        reference='''
class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        fleets = 0
        lead = -1.0
        for p, s in sorted(zip(position, speed), reverse=True):
            t = (target - p) / s
            if t > lead:
                fleets += 1
                lead = t
        return fleets
''',
    ),
    problem(
        slug="largest-rectangle-in-histogram",
        title="Largest Rectangle in Histogram",
        difficulty="HARD",
        topics=["stack"],
        tags=["monotonic-stack", "array"],
        statement="""
A histogram has bars of width 1 whose heights are given by `heights`. Return the area of the largest axis-aligned rectangle that fits entirely inside the histogram.
""",
        constraints="- `1 <= heights.length <= 10^5`\n- `0 <= heights[i] <= 10^4`",
        hints=["For each bar, the best rectangle using its full height extends to the nearest shorter bar on each side.", "A stack of increasing heights finds both boundaries in one pass."],
        editorial="Keep a stack of `(startIndex, height)` with increasing heights. When a shorter bar arrives, pop taller bars, computing `height * (i - start)` for each, and let the new bar inherit the start of the last popped bar. After the scan, flush the stack using `n` as the right edge. O(n).",
        signature=fn("largestRectangleArea", [("heights", "int[]")], "int"),
        samples=[([[2, 4, 5, 1, 3]], "Bars 4 and 5 give a 4 x 2 = 8 rectangle."), ([[3, 3]], "Both bars: 3 x 2 = 6.")],
        hidden=_histogram_cases,
        reference='''
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        st = []
        best = 0
        for i, h in enumerate(heights):
            start = i
            while st and st[-1][1] > h:
                j, hh = st.pop()
                if hh * (i - j) > best:
                    best = hh * (i - j)
                start = j
            st.append((start, h))
        n = len(heights)
        for j, hh in st:
            if hh * (n - j) > best:
                best = hh * (n - j)
        return best
''',
    ),
]
