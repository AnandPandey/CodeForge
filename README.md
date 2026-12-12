# CodeForge

[![Live demo](https://img.shields.io/badge/Live%20demo-codeforge--coding.vercel.app-3b82f6?style=for-the-badge&logo=vercel)](https://codeforge-coding.vercel.app/)
[![GitHub](https://img.shields.io/badge/GitHub-AnandPandey%2FCodeForge-181717?style=for-the-badge&logo=github)](https://github.com/AnandPandey/CodeForge)

**Live:** https://codeforge-coding.vercel.app/ ·
[Roadmap](https://codeforge-coding.vercel.app/roadmap) ·
[Problems](https://codeforge-coding.vercel.app/problems) ·
[Sign up](https://codeforge-coding.vercel.app/signup)

![CodeForge landing page](linkedin-post/images/01-landing.png)

A free, self-hostable coding practice platform in the spirit of NeetCode and LeetCode:

- **CodeForge Originals**: 150 problems written for this platform (original tasks, statements and hidden tests, all judged),
- a **DSA roadmap** (17 topics) and a **420-problem catalog** (NeetCode's public list: Blind 75, CodeForge 150 and the practice list) with NeetCode's difficulty ratings. **All 150 CodeForge 150 problems (plus a few extras) are judged here** with original statements and hidden tests; the rest link to the original problem and can be marked solved by hand;
- a **real online judge** for **Python, Java, C++ and JavaScript**, running in a sandboxed Docker container;
- an **importer for university contest problems**: upload `.html` / `.htm` pages (or a `.zip` with test files), review and correct what was extracted, add hidden tests, and solve them in the same workspace;
- a Monaco **coding workspace**, lists and study plans (one record per problem, many lists), a contest archive, bookmarks, notes, submissions, progress tracking, Ctrl+K search, an admin panel, dark/light themes, and **GitHub solution sync** (OAuth, private repo by default, one commit per sync; see [docs/GITHUB.md](docs/GITHUB.md)).

Everything runs locally with Docker Compose. No paid APIs, no credit card.

> The original statements are written for CodeForge. Where a problem practices the same idea as a well-known public problem, it links to it for further study.

## Screenshots

| Problem workspace | Features |
| --- | --- |
| ![Workspace](linkedin-post/images/05-problem-workspace.png) | ![Features](linkedin-post/images/02-landing-features.png) |
| ![Roadmap](linkedin-post/images/04-roadmap.png) | ![Problems](linkedin-post/images/03-problems.png) |

---

## Quick start (local, ~5 minutes)

Prerequisites: **Node.js 20+**, **Docker** (Docker Desktop on Windows/macOS), **Git**. Python 3 is only needed if you rebuild the curated content.

```bash
git clone https://github.com/AnandPandey/CodeForge.git
cd CodeForge
cp .env.example .env            # defaults work as-is for local development
docker compose up -d --build    # PostgreSQL (port 5433) + judge (port 2358); first build takes a few minutes
npm install
npx prisma migrate deploy       # create the schema
npm run db:seed                 # topics, the 420-problem catalog, judged content, lists and plans (no users, no fake progress)
npm run dev                     # http://localhost:3000
```

Then open http://localhost:3000, click **Sign up**, and start solving. Accounts whose email is listed in `ADMIN_EMAILS` (default `admin@codeforge.local`) become admins.

Check the stack: `curl http://localhost:3000/api/health` reports the database and judge status.

### Email in local mode
There is no free SMTP by default. Verification and password-reset links are **printed in the server log**, and in development they are also shown on screen. (With `AUTH_PROVIDER=supabase`, Supabase sends real emails.)

---

## Deploy your own

CodeForge has three parts: the **Next.js app**, **PostgreSQL**, and the **judge**. The live demo runs the app on Vercel and the database on Supabase; the judge needs a long-running Docker host, so it cannot run on Vercel.

| Part | Where | Cost |
| --- | --- | --- |
| App | [Vercel](https://vercel.com) (Hobby) | Free |
| Database | [Supabase](https://supabase.com) Postgres | Free tier |
| Judge | Any Docker host (your PC + Cloudflare Tunnel, Oracle Always Free VM, or a small VPS) | Free to a few USD/month |

1. **Fork and clone** this repo.
2. **Database:** create a Supabase project, copy the pooled connection string into `DATABASE_URL` and the direct one into `DIRECT_URL`, then run `npx prisma migrate deploy` and `npm run db:seed`. Run `supabase/rls.sql` in the SQL editor.
3. **Judge:** on your Docker host run
   ```bash
   JUDGE_API_TOKEN=$(openssl rand -hex 32) docker compose up -d judge
   ```
   and put it behind HTTPS (Caddy or Cloudflare). Never expose it without the token.
4. **App:** import the repo in Vercel and set `APP_URL`, `DATABASE_URL`, `DIRECT_URL`, `AUTH_PROVIDER`, `ADMIN_EMAILS`, `JUDGE_URL` and the same `JUDGE_API_TOKEN` (see `.env.example`). Build command: `npm run build`.
5. **Check:** open `https://YOUR-APP/api/health`; it should report the database and judge as `ok`.

The app refuses to start in production with weak defaults (short judge token, default admin email, dev database password). Full details, limits and troubleshooting: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

---

## Scripts

| Command | What it does |
| --- | --- |
| `npm run dev` | Next.js dev server |
| `npm run build` / `npm start` | Production build / server |
| `npm run lint`, `npm run typecheck` | ESLint, TypeScript |
| `npm test` | Unit tests (parser, ZIP safety, test pairing, checkers, drivers, streaks) |
| `npm run test:integration` | Judge integration tests (needs the judge running) — real Java/C++/JS/Python solutions |
| `npm run test:e2e` | Playwright end-to-end tests (needs the whole stack; run `npx playwright install chromium` once) |
| `npm run db:seed` | Seed/refresh curated content (idempotent) |
| `npm run content:build` | Rebuild judged problems (`content/problemset/*.py` → `content/built/*.json`; needs the judge) |
| `npm run content:verify` | Re-run every reference solution on the real judge against the stored tests |

---

## How it works (short version)

```
Browser ──► Next.js (App Router, route handlers) ──► PostgreSQL (Prisma)
                     │
                     └── HTTP + token ──► Judge container (judge/server.mjs)
                                            compiles & runs code as an unprivileged
                                            per-slot user with rlimits, no network
```

- **One problem model** for curated and imported problems; both use the same tests, submissions and judge.
- **FUNCTION problems** (LeetCode style): you implement `class Solution`; a generated driver feeds JSON arguments and prints the result. **STDIN/STDOUT problems** (contest style): you write the whole program.
- **Run** executes samples (or your custom input). **Submit** executes every test; a problem is **solved only when all tests pass**. Problems without hidden tests return **“Passed samples (unofficial)”**, never “Accepted”.
- **Hidden tests never leave the server**: the browser only gets status/time/memory for them.

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · Security: [docs/SECURITY.md](docs/SECURITY.md) · Hosting & free-tier limits: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) · Progress log: [PROJECT_STATUS.md](PROJECT_STATUS.md)

---

## Importing contest problems

1. **Contest Archive → New contest** (name, university, year, round).
2. **Import HTML**: drag in one or more `.html`/`.htm` files, or a `.zip`:
   ```
   problem.zip
     statement.html
     tests/1.in  tests/1.out
     tests/2.in  tests/2.out
   ```
   (`input1.txt`/`output1.txt`, `.ans` and a `tests.json` are also understood; one folder per problem works for multi-problem ZIPs.)
3. Review each extracted problem. Fields that weren't found are highlighted; nothing is invented. For unusual page layouts, supply CSS selectors under *Custom extraction rules*.
4. Save. Examples become visible sample tests; ZIP test files become hidden tests. Add more in the test manager (manual, JSON, or ZIP), reorder them, and optionally check them against a **reference solution** run in the same sandbox.

JSON test format:
```json
[
  { "input": "5\n1 2 3 4 5", "expectedOutput": "15" },
  { "input": "3\n10 20 30", "expectedOutput": "60" }
]
```

Contests can be exported as a `.codeforge.json` package (including tests) and imported elsewhere.

---

## The problem catalog and difficulty

`content/vendor/neetcode-problem-site-data.json` is NeetCode's public problem list from [neetcode-gh/leetcode](https://github.com/neetcode-gh/leetcode) (MIT, license in `content/vendor/`). From it CodeForge uses **only facts**: title, difficulty, pattern, list membership, and the LeetCode slug. **No statements are copied.** Difficulty is NeetCode's rating, verbatim, and the content build refuses a judged problem whose difficulty differs. Custom/imported problems get an estimated difficulty that is marked "est.".

- **One record per problem.** Blind 75, CodeForge 150 and the practice list are *collections* that reference problems, so a problem in several lists is still one row with one progress state.
- **Judged vs link-out.** Problems with CodeForge tests open the full workspace. Others show a reference page (link to the original, a free LintCode link for LeetCode-premium ones, notes, bookmark) and can be marked solved by hand; that progress is labeled "self-reported".
- **Not bundled:** CodeForge 250 membership (not in the MIT dataset) and company tags (LeetCode's are proprietary). Admins can import both from the Admin page if they have the right to use that data; the Company filter appears once tags exist.

## Authoring judged problems

Judged problems are Python modules in `content/problemset/` (see [content/AUTHORING.md](content/AUTHORING.md)): an original statement, a LeetCode-compatible signature, a reference solution, and test generators. `npx tsx scripts/build-content.ts <module>` runs the reference on the real judge to produce expected outputs. FUNCTION problems support arrays, `list<…>`, linked lists (`ListNode`, cycles, random pointers), trees (`TreeNode`, node references), graph nodes, in-place `void` answers, design classes and codecs; answers can be compared exactly, order-insensitively, or by a special checker (e.g. any valid topological order).

## License / content
Code: your repository's license. Curated statements in `content/` are original to this project.
