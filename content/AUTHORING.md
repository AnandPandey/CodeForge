# Authoring judged problems

Judged problems live in `content/problemset/<module>.py`. Each module defines `PROBLEMS = [problem(...), ...]` using helpers from `content/cf.py`. Read `content/problemset/nc150_core.py` first: it shows every feature (function, ListNode, cycle list, random-pointer list, graph clone, tree node references, in-place `void`, design class, codec round-trip).

Build and verify a module (the judge must be running: `docker compose up -d judge`):

```
npx tsx scripts/build-content.ts <module>
```

This validates every test input against the signature, runs your Python reference solution on the real judge, records its output as the expected output, and writes `content/built/<module>.json`. It fails on any reference error, timeout, invalid input, wrong difficulty, unknown slug, or fewer than 5 hidden tests. Iterate until it prints `wrote content/built/<module>.json`.

## Rules

1. **Original statements.** Write every statement, hint and editorial in your own words. Never copy or closely paraphrase LeetCode/NeetCode text or examples. The *task* (inputs → output) must be the same as the well-known problem so solutions written for it are accepted here.
2. **Slug, title, difficulty** must match `content/vendor/neetcode-problem-site-data.json` (`link` without the trailing `/` is the slug; difficulty Easy/Medium/Hard → EASY/MEDIUM/HARD). The build checks this.
3. **Topics** use CodeForge topic slugs (see `TOPICS` in cf.py). Map 1-D/2-D Dynamic Programming → `dynamic-programming`, Heap / Priority Queue → `heap`, Math & Geometry → `math-geometry`, Bit Manipulation → `bit-manipulation`. First topic = the NeetCode pattern; add a second only if clearly relevant.
4. **Signature = LeetCode's** method name, parameter names and order, and types (use `list<...>` types where LeetCode Java uses `List<...>`, arrays where it uses arrays). Available types are listed in `lib/judge/spec.ts`. In-place problems use return type `void` with `output_param`. Design problems use `cls(...)`; codecs use `roundtrip(...)`.
5. **Checker.** Default `LINES` (exact JSON answer; doubles compared with 1e-5 tolerance). Use `ANY_ORDER` when the answer is a list "in any order", `ANY_ORDER_NESTED` when inner lists are also unordered (e.g. Subsets, Group Anagrams, 3Sum). `SPECIAL` only with an existing judge: `longest-palindromic-substring`, `course-schedule-ii`, `alien-dictionary`. If a problem has several valid answers that none of these cover, design the tests so the answer is unique, or report it — do not add judges or edit shared files.
6. **Tests.**
   - 1–3 samples (small, illustrative, original — not LeetCode's examples) + 6–12 hidden tests.
   - Hidden tests must cover edge cases (empty/minimum sizes, duplicates, negatives, all-equal, already-sorted, single element, etc.) **and** at least one test near the stated maximum size so that a brute-force solution that LeetCode would reject exceeds the time limit. If a typical accepted O(n log n)/O(n) Python solution would be too slow at LeetCode's full limits, lower the stated constraint to what you test.
   - Respect the stated constraints exactly; keep answers deterministic and inputs reproducible (use the `rng` passed to `hidden`).
   - Keep binary-tree depth ≤ 10,000 and total input per problem under ~2 MB.
   - Numbers must fit in a signed 32-bit int unless the type is `long` (also stay below 2^53 for JavaScript).
7. **Reference solution**: LeetCode-style Python 3 (`class Solution` / the design class / `Codec`). `ListNode`, `TreeNode`, `Node`, `typing`, `collections`, `heapq`, `bisect`, `itertools`, `functools`, `math` are available. It must be correct and comfortably fast (the build prints its max time; stay under ~1/3 of `time_limit_ms`).
8. Only create/edit your own module file. Do not change shared code (`lib/`, `cf.py`, `build.py`, scripts). If something you need is missing, report it.

## CodeForge Originals (`originals*.py` modules)

Modules named `originals.py` or `originals_<theme>.py` hold problems that exist only on CodeForge. They are exempt from rules 1-2 above (there is no dataset entry) and instead follow these rules:

- **Genuinely new tasks.** Do not author a problem that is the same task as a LeetCode, NeetCode or well-known textbook problem under another name. Invent a new scenario *and* a new input/output task, so that nobody can look up the answer. Familiar techniques (two pointers, DP, BFS ...) are fine; copied tasks are not.
- Slug: lowercase kebab-case, unique across `content/problemset/*.py` and not in `content/vendor/neetcode-problem-site-data.json`. Title in Title Case. Difficulty is *your* honest estimate; it is shown as "est." in the UI.
- Everything else (signature conventions, checkers, tests, reference solutions, time limits) is unchanged.
