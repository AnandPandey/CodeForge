"""
CodeForge content authoring helpers.

A problem module (content/problemset/<name>.py) defines PROBLEMS: a list of
dicts created with problem(...). Expected outputs are NOT written by hand: the
build runs each reference solution on the real judge (scripts/build-content.ts)
so expected outputs always come from the same drivers users are judged with.

Wire format (one JSON value per argument line), see lib/judge/spec.ts:
  ListNode [1,2,3] | TreeNode [3,9,20,null,null,15,7] | TreeNodeRef 5
  ListNodeCycle [[3,2,0,-4],1] | RandomList [[7,null],[13,0]] | GraphNode [[2,4],[1,3],[2,4],[1,3]]
  char "a" | uint32 0..4294967295 | arrays/lists are JSON arrays
Kinds:
  function  : samples/hidden items are lists of argument values, one per parameter
  class     : items are [ops, args], e.g. [["MinStack","push","getMin"], [[],[3],[]]]
  roundtrip : items are [value]
"""
import random
from collections import deque

CHECKERS = ("LINES", "ANY_ORDER", "ANY_ORDER_NESTED", "SPECIAL")
SPECIAL_JUDGES = ("longest-palindromic-substring", "course-schedule-ii", "alien-dictionary")
DIFFICULTIES = ("EASY", "MEDIUM", "HARD")
TOPICS = (
    "arrays-hashing", "two-pointers", "sliding-window", "stack", "binary-search", "linked-list", "trees",
    "tries", "heap", "backtracking", "graphs", "advanced-graphs", "dynamic-programming", "greedy",
    "intervals", "bit-manipulation", "math-geometry",
)


def problem(*, slug, title, difficulty, topics, statement, signature, reference, samples, hidden,
            tags=(), constraints=None, hints=(), editorial=None, checker="LINES", special_judge=None,
            time_limit_ms=2000, memory_limit_mb=256, input_format=None, output_format=None):
    """Registers one problem. `hidden` is a function taking a random.Random and returning a list of items."""
    assert difficulty in DIFFICULTIES, (slug, difficulty)
    assert all(t in TOPICS for t in topics) and topics, (slug, topics)
    assert checker in CHECKERS, (slug, checker)
    assert checker != "SPECIAL" or special_judge in SPECIAL_JUDGES, (slug, special_judge)
    assert samples and all(isinstance(s, tuple) and len(s) == 2 for s in samples), (slug, "samples must be (item, explanation) tuples")
    return dict(
        slug=slug, title=title, difficulty=difficulty, topics=list(topics), tags=list(tags), statement=statement,
        constraints=constraints, hints=list(hints), editorial=editorial, signature=signature, reference=reference,
        samples=samples, hidden=hidden, checker=checker, special_judge=special_judge, time_limit_ms=time_limit_ms,
        memory_limit_mb=memory_limit_mb, input_format=input_format, output_format=output_format,
    )


# ---------------------------------------------------------------------------
# Signature helpers
# ---------------------------------------------------------------------------
def fn(name, params, returns, output_param=None):
    """params: list of (name, type) tuples."""
    sig = {"name": name, "params": [{"name": n, "type": t} for n, t in params], "returnType": returns}
    if output_param is not None:
        sig["outputParam"] = output_param
    return sig


def cls(class_name, ctor_params, methods):
    """methods: list of (name, [(param, type)], returnType)."""
    return {
        "kind": "class", "className": class_name,
        "constructorParams": [{"name": n, "type": t} for n, t in ctor_params],
        "methods": [{"name": m, "params": [{"name": n, "type": t} for n, t in ps], "returnType": r} for m, ps, r in methods],
    }


def roundtrip(class_name, encode, decode, value_type):
    return {"kind": "roundtrip", "className": class_name, "encode": encode, "decode": decode, "valueType": value_type}


# ---------------------------------------------------------------------------
# Generators (wire values)
# ---------------------------------------------------------------------------
def ints(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def distinct(rng, n, lo, hi):
    return rng.sample(range(lo, hi + 1), n)


def random_tree(rng, n, lo=-100, hi=100, values=None):
    """Random binary tree with n nodes, as a level-order wire list."""
    if n == 0:
        return []
    vals = values if values is not None else [rng.randint(lo, hi) for _ in range(n)]
    nodes = [{"v": vals[0], "l": None, "r": None}]
    for i in range(1, n):
        while True:
            p = rng.choice(nodes)
            side = rng.choice("lr")
            if p[side] is None:
                child = {"v": vals[i], "l": None, "r": None}
                p[side] = child
                nodes.append(child)
                break
    return tree_to_wire(nodes[0])


def bst(rng, values):
    """BST built by inserting values in the given order, as a wire list."""
    root = None
    for v in values:
        node = {"v": v, "l": None, "r": None}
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
    return tree_to_wire(root)


def chain_tree(values, side="r"):
    """Degenerate tree (a path), useful for depth edge cases."""
    root = None
    cur = None
    for v in values:
        node = {"v": v, "l": None, "r": None}
        if root is None:
            root = node
        else:
            cur[side] = node
        cur = node
    return tree_to_wire(root)


def tree_to_wire(root):
    if root is None:
        return []
    out = []
    q = deque([root])
    while q:
        n = q.popleft()
        if n is None:
            out.append(None)
            continue
        out.append(n["v"])
        q.append(n["l"])
        q.append(n["r"])
    while out and out[-1] is None:
        out.pop()
    return out


def word(rng, n, alphabet="abcdefghijklmnopqrstuvwxyz"):
    return "".join(rng.choice(alphabet) for _ in range(n))


def grid(rng, rows, cols, alphabet):
    return [[rng.choice(alphabet) for _ in range(cols)] for _ in range(rows)]
