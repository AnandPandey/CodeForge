# CodeForge — Project Status

_Last updated: 2026-12-10_

## Current phase
Phase 10 (QA) complete for the core product; Phase 11 docs written. Hosted deployment has not been performed.

## Definition of done — status
| Requirement | Status | Evidence |
| --- | --- | --- |
| Register / log in / log out / reset / verify | ✅ (local auth) | E2E `standard-workflow.spec.ts`; manual |
| Browse problems, open one, write Java, run, real compile + execution | ✅ | E2E + manual (javac errors, 2/2 samples) |
| Real verdicts against real tests (AC/WA/CE/RE/TLE/MLE/OLE) | ✅ | E2E verdict test, judge integration tests |
| Upload university contest HTML, extract, correct, add tests | ✅ | E2E `custom-contest-workflow.spec.ts`, parser unit tests |
| Imported problem executable, submit, real results | ✅ | same E2E (sample-passing hack rejected by hidden tests) |
| Hidden tests private | ✅ | E2E asserts API payloads + page HTML |
| Submission history, solved status persist across refresh and re-login | ✅ | E2E |
| Runs locally with documented steps; builds; tests pass | ✅ | README; `next build` ok; 41 unit + 15 integration + 5 E2E passing |

## Architecture decisions
- Kept the repo's stack: Next.js 16.4 App Router, React 19, Prisma 7 + `@prisma/adapter-pg`, Tailwind v4 with the existing token design system (dark default + light theme). shadcn/ui not added (the repo already had a consistent small kit).
- Custom self-hosted judge (`judge/`) instead of Judge0/Piston (both need privileged containers; Judge0 needs cgroup v1). See docs/ARCHITECTURE.md and docs/SECURITY.md.
- One `Problem`/`TestCase`/`Submission` model for curated and imported problems (instead of separate Custom* tables) so both use the identical judge path.
- `FUNCTION` mode (LeetCode-style `Solution` class + generated drivers for 4 languages) and `STDIN_STDOUT` mode (contest style).
- Sample-only problems return `PASSED_SAMPLES`, never `ACCEPTED`, and are not marked solved.
- Auth: `AUTH_PROVIDER=local` (default) or `supabase`. Authorization in `lib/access.ts`; admins don't see other users' private problems.
- `cacheComponents` disabled (all pages are per-user/dynamic). Tailwind source scanning restricted (`app/globals.css`) so it never scans the 18 MB dataset.
- Migrations were squashed into a new `init` (the earlier single-user ContestLab schema was incompatible).

## Completed features
Landing page (real stats) · auth pages · dashboard (stats, 7-day activity chart, streaks, topic & difficulty progress, recently solved, continue, bookmarks, recent submissions, contest progress) · roadmap (17 topics, stages from prerequisites, recommendations, search) · topic pages · problem explorer (search, topic/difficulty/source/status/bookmark filters, sort, pagination) · study plans (CodeForge Core 44, Blind 75 reference list, Contest Prep Sprint; filters; continue; manual ticks for external items) · workspace (resizable split panes, Monaco, 4 languages, font size, light/dark editor, reset, autosave to DB / localStorage for guests, custom input, test cases, results, submissions, notes, editorial & hints, bookmarks, shortcuts Ctrl+Enter / Ctrl+Shift+Enter / Ctrl+S) · judge (sandboxed, real metrics) · importer (HTML/HTM/ZIP, multi-file, drag & drop, configurable CSS selectors, sanitized preview, missing-field highlighting, tests from ZIP/JSON) · test manager (manual, JSON, ZIP, edit, delete, reorder, sample/hidden toggle, add examples, reference-solution validation and output generation) · contest archive (create/edit/delete, university/year/round, private/public with rights confirmation, search, progress, export/import packages) · bookmarks · notes (search) · submissions history · profile & password change · Ctrl+K global search · admin (stats, curated problems, topics CRUD, JSON dataset import, plan creation, public contests) · Supabase RLS lockdown SQL · docs.

## Tests
- `npm test` — 41 unit tests: HTML parser (3 page styles, rules, XSS stripping, missing fields), heading classifier, ZIP traversal/bomb/limits, test pairing, JSON tests, checkers, driver generation, streaks.
- `npm run test:integration` — 15 tests: real Java/C++/JS solutions through the judge, WA, CE, line numbers.
- `npm run content:verify` — all 44 reference solutions pass all 316 tests on the judge.
- `npm run test:e2e` — 5 Playwright tests: both required workflows end to end, verdicts, guest restrictions, cross-user privacy.

## Not done / known limitations
- **Supabase Auth path** is implemented but not exercised against a live Supabase project (no project available in this environment).
- **Email delivery** in local mode: links are logged (and shown in development); no SMTP integration.
- **Code formatting** button not implemented (Monaco ships no formatters for Python/Java/C++ without extra language servers).
- **NeetCode 150/250** plans are not bundled (proprietary curation); admins can import any list as a plan.
- **Light theme**: tokens verified via computed styles; the browser-pane screenshots did not reflect the switch, so it has not been visually reviewed.
- Rate limiter is in-memory per process.
- No hosted deployment has been done (Vercel/Supabase/judge host steps are documented in docs/DEPLOYMENT.md).
- An existing Neon database from the earlier ContestLab milestones must be reset before `prisma migrate deploy` (migrations were squashed).

## Exact next tasks (if continuing)
1. Create a Supabase project, set `AUTH_PROVIDER=supabase`, and run the E2E suite against it.
2. Deploy: app to Vercel, judge to a VM behind HTTPS; run `supabase/rls.sql`.
3. Optional: shared rate limiter, SMTP mailer, an E2E test for multi-problem ZIP import, more curated problems via `content/build_problems.py`.
