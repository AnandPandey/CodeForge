# Architecture

## Components

| Part | Tech | Where |
| --- | --- | --- |
| Web app (UI + API) | Next.js 16 App Router, React 19, TypeScript, Tailwind v4 | `app/`, `components/`, `lib/` |
| Database | PostgreSQL 16 via Prisma 7 (`@prisma/adapter-pg`) | `prisma/schema.prisma` |
| Auth | Local (bcrypt + DB sessions) or Supabase Auth | `lib/auth/`, `app/api/auth/*`, `proxy.ts` |
| Judge | Node.js service in a hardened Docker container | `judge/` |
| Curated content | Python modules → judge-verified JSON → seed | `content/problemset/`, `content/built/`, `prisma/seed.ts` |
| Catalog | NeetCode dataset (MIT) → problems + collections | `content/catalog.ts`, `content/vendor/` |
| GitHub sync | OAuth App + Git Data API | `lib/github/`, `app/api/github/`, docs/GITHUB.md |
| UI primitives | shadcn/ui (Radix + cva + `cn`) on CodeForge tokens | `components/ui/`, `components.json` |

The judge is a separate process/container. **User code is never executed in the Next.js process.**

## Why a custom judge instead of Judge0 / Piston
- **Judge0 CE** needs privileged containers and cgroup v1 (isolate). Docker Desktop/WSL2 and most modern hosts use cgroup v2, where Judge0 1.13 fails without kernel boot changes.
- **Piston** also needs privileged mode; its public API is no longer open, and the brief says not to depend on a public execution API.
- The CodeForge judge (`judge/server.mjs`, ~400 lines, no dependencies) gives the properties we need on a stock Docker install: compile + run, per-test time/memory, TLE/MLE/RE/OLE/CE detection, isolation between concurrent jobs and no network. `lib/judge/client.ts` is the only integration point, so swapping in Judge0 later means re-implementing one function.

## Data model (main tables)
- `User`, `Session`, `AuthToken` — accounts; sessions and tokens store only SHA-256 hashes.
- `Topic`, `ProblemTopic` — roadmap.
- `Problem` — curated (`source=CURATED`, no owner, public) and imported/custom (`source=CUSTOM`, owned, `PRIVATE` by default, optional `isDraft`). Holds statement (Markdown), limits, `mode` (`FUNCTION`/`STDIN_STDOUT`), `functionSpec`, starter code, `checker`, optional reference solution and the original uploaded HTML (private).
- `TestCase` — `isSample` (visible) or hidden.
- `Submission` — every Run and Submit, with per-test results (hidden tests: status/time/memory only).
- `UserProblemState` — solved/attempts/last verdict + code drafts (JSON per language).
- `Bookmark`, `ProblemNote` — per user.
- `Contest` — university contest archive (owner, university, year, round, visibility).
- `Collection` + `CollectionProblem` — lists (Blind 75, CodeForge 150, …) and study plans; members are problems, never copies. `Company` + `ProblemCompany` — admin-imported tags. `Problem.leetcodeSlug` is unique, so a real problem exists once.
- `UserProblemState.selfReported` — progress for problems CodeForge cannot judge.
- `GithubConnection` (encrypted token, repo, settings) and `GithubSync` (one row per user/problem/language with status and error).

Decision: the brief listed separate `CustomProblem/CustomTestCase/CustomSubmission` tables. They were unified with the curated ones so both kinds share one judge path, one workspace and one set of queries.

## Judging pipeline (`lib/judge/run.ts`)
1. Load the problem and tests. Run → samples (or custom input; if the author stored a reference solution, it is run first to produce the expected output). Submit → samples + hidden, samples first.
2. Build the program (`lib/judge/harness.ts`, signatures in `lib/judge/spec.ts`): for `FUNCTION` problems append a language-specific driver that parses one JSON argument per line (lists, trees, nodes, design-class operations, codecs), calls the user's code, and prints the answer after a marker. Python/JS drivers interpret the embedded signature; Java/C++ drivers are generated per signature.
3. `POST /execute` to the judge with source, inputs, time and memory limits. The judge never receives expected outputs.
4. Grade each test with the problem's checker (`lib/judge/compare.ts`: exact/structural JSON with float tolerance, order-insensitive, or a special judge in `lib/judge/special.ts`).
5. Verdict = first failing test's status; all pass → `ACCEPTED`, or `PASSED_SAMPLES` if the problem has no hidden tests (not official, doesn't mark solved).
6. Store the submission; for Submit, update `UserProblemState` (solved only on `ACCEPTED`; never un-solved).

## Importer (`lib/importer/`)
- `parse-html.ts` — cheerio DOM parsing. Order of precedence: user CSS selectors → known structures (title classes, `section-title` headings, `<pre>` under sample headings, Input/Output tables) → heading keyword heuristics → regexes for time/memory limits, difficulty and tags. Converts sections to Markdown (turndown), normalizes `$$$…$$$` / `\(…\)` math, drops unsafe images. Returns `missing[]` for anything not found.
- `zip.ts` — in-memory extraction with entry count, per-file, total and compression-ratio limits; rejects path traversal.
- `tests.ts` / `package.ts` — pairing `1.in`/`1.out`, `input1.txt`/`output1.txt`, `.ans`, `tests.json`; multi-problem ZIPs (one folder per problem); inlining of small images from the ZIP as data URIs.
- Nothing is saved by the parse step; the user reviews and saves through `POST /api/problems`.

## API surface (route handlers under `app/api`)
`auth/*`, `problems` (+ `[id]`, `code`, `note`, `bookmark`, `testcases` (+ `import`, `reorder`, `[testCaseId]`), `validate-reference`, `original-html`), `submissions` (+ `[id]`), `contests` (+ `[id]`, `export`, `import`), `import/parse`, `plans` (+ item check), `search`, `notes`, `profile`, `progress`, `health`, `admin/{topics,import,plans}`.

All handlers go through `route()` (`lib/api.ts`) for consistent JSON errors, and every handler that touches user or private data calls `requireUser()` / `requireAdmin()` and the helpers in `lib/access.ts`.
