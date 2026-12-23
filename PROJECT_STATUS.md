# CodeForge — Project Status

_Last updated: 2026-12-11_

## Where things stand
Phase 2 (catalog + CodeForge 150 judging + GitHub sync + shadcn/ui) is implemented and verified: lint, types, 112 unit tests, judge integration tests, production build, and 10/10 end-to-end tests (including the real-GitHub spec) pass on Next.js 16.5.1.

## What exists
**Platform (phase 1, merged):** auth (local or Supabase), roadmap, explorer, workspace (Monaco, 4 languages), sandboxed judge, HTML/ZIP contest importer with test management, contest archive, bookmarks, notes, submissions, dashboard, admin, Ctrl+K search, light/dark themes.

**Phase 2:**
- **Catalog**: 420 problems from NeetCode's public list (MIT; `content/vendor/`), facts only, NeetCode's difficulty kept verbatim and enforced by the content build. One `Problem` row per real problem (`leetcodeSlug` unique); Blind 75 / CodeForge 150 / practice list are `Collection`s.
- **Judged content**: all 150 CodeForge 150 problems + 51 extra catalog problems + **151 CodeForge originals** = **352 problems, 4,250 tests**, original statements, reference solutions run on the real judge to produce expected outputs. 37 phase-1 originals that duplicated catalog problems were retired by the seed.
- **Judge drivers** for Python/Java/C++/JS: arrays, `list<…>`, `char`, `uint32`, linked lists (cycles, random pointers), trees (+ node references), graph nodes, in-place `void`, design classes, codecs. Checkers: exact/structural JSON, order-insensitive, nested order-insensitive, special judges (palindrome, topological order, alien dictionary).
- **Link-out problems** (no CodeForge tests; 219 of the 420 catalog problems at the time of writing, the rest are judged): reference page, free alternative link for premium problems, self-reported progress (labeled), notes, bookmarks.
- **Filters**: list, topic, difficulty, judged/link-out, source, status, bookmark; company filter appears when an admin has imported tags.
- **Admin**: import collections (e.g. CodeForge 250 if the admin may use it) and company tags; both accept only existing problem slugs.
- **GitHub sync** (docs/GITHUB.md): OAuth, AES-256-GCM encrypted token, create/select repo (private default), auto + manual sync, retry, status, disconnect + revoke.
- **shadcn/ui**: `components.json`, `cn()`, Button, Input/Textarea/NativeSelect, Label, Badge, Progress, Tabs, Dialog, AlertDialog (promise-based confirm replaces `window.confirm`), DropdownMenu, Checkbox, Tooltip on Radix. `components/ui/form.tsx` is a compatibility layer so existing call sites keep working. Selects are native `<select>` styled like shadcn inputs (keeps form semantics and mobile behavior).

## Verified
| Area | Evidence |
| --- | --- |
| Judged content | `npm run content:verify`: all 352 reference solutions pass all stored tests on the judge |
| Drivers | 30 solution tests (Java/C++/JS) for linked lists, cycles, random lists, graphs, trees, in-place, design classes, codecs; compile test over all 90 distinct signature shapes × 4 languages; round-trip of every value type × 4 languages (it found and fixed a real C++ bug) |
| Checkers/spec/catalog/GitHub logic | 112 unit tests |
| GitHub | `scripts/github-live-check.ts` against real GitHub (15 checks: private default, single commit, layout, in-place update, no duplicates, no-op sync, auth error mapping); app-level e2e against real GitHub (auto-sync, update, manual sync, revoked token → retry, disconnect, token encrypted at rest and absent from responses) |
| Lint / types | clean (4 warnings in an untracked `.github/modernize/` folder not created by this work) |
| E2E | 10/10 Playwright tests pass on the final code (catalog, structures through the judge, phase-1 workflows, custom contest, GitHub sync against real GitHub) |
| Production build | `next build` exits 0 (needed Next.js 16.4.2 → 16.5.1, see decisions) |

## Decisions
- **Next.js 16.4.2 → 16.5.1** (with `eslint-config-next`): `next build` began failing with a security error because 7 moderate advisories (GHSA-mfr8-8qww-v76h and others, affecting 16.0.0–16.4.4) apply to 16.4.2; confirmed independently with `npm audit`. 16.5.1 is a non-major fix and the full gate suite passes on it. Other transitive advisories reported by `npm audit` (Prisma CLI tooling, cheerio, DOMPurify via Monaco, …) were not addressed here.
- Catalog uses only factual metadata from an MIT dataset; statements are original. CodeForge 250 and company tags are not bundled (not in that dataset / proprietary).
- Difficulty: NeetCode's rating verbatim. Custom/imported problems default to an estimate flagged `difficultyEstimated` and shown as "est.".
- Collections replace study-plan items; self-reported progress is allowed only for problems with no tests.
- GitHub: one atomic commit per sync via the Git Data API; scope `repo`; GitHub App (finer-grained) was not used because the requirement was OAuth.
- The judge output cap is 4 MB (large backtracking outputs); `.gitattributes` pins LF for `judge/` (CRLF broke the container entrypoint on Windows).

## CodeForge Originals
151 problems that exist only on CodeForge (4 from phase 1 + 100 in batch 1 + 46 in batch 2 + 1 in batch 3: 42 Easy / 79 Medium / 30 Hard across all 17 topics). Each has an original statement, hints, an editorial, samples and 6-14 hidden tests including a near-maximum-size test, and a Python reference solution run on the real judge. Difficulty is the author's estimate and is shown as "est.". Authoring rules are in `content/AUTHORING.md`. Several authors also cross-checked references against brute force on random small inputs; not every problem got that check, and the tests were produced by generators, not human review. Batches 1 and 2 are a start toward a larger set; add more as `content/problemset/originals_<theme>.py` modules.

## Known limitations / not done
- **Size:** the built test data (originals and judged catalog problems) is about 450 MB uncompressed (roughly 40% of that when compressed in git), which makes seeding a remote database slow (the bulk-copy method in the deployment notes took about 10 minutes for 63 MB). Supabase's free 500 MB tier still fits (about 210 MB total), but leaves less headroom.
- **The browser OAuth redirect to github.com is untested** (needs a registered OAuth App and a human). Callback state check and code exchange are unit-tested; try the flow once by hand.
- Design problems have lowered call limits (e.g. 2·10^4 operations); some binary-search problems accept O(n) solutions as LeetCode does (O(log n) is stated, not enforced).
- Retiring superseded curated problems on seed deletes users' progress on them (acceptable here; note for deployed instances).
- Supabase Auth path is implemented but untested against a live project. No SMTP in local mode. No code-format button. Light theme verified via computed styles only. Not deployed.

## Next tasks
1. Register a GitHub OAuth App and try the connect flow by hand.
2. Review the remaining `npm audit` advisories (mostly dev tooling).
3. Run a full-page visual pass of the pages touched by the shadcn migration.
