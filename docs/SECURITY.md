# Security

## Code execution sandbox (judge/)
User code runs only inside the judge container, never in the web server.

| Control | Implementation |
| --- | --- |
| Separate process & container | `judge` service in `docker-compose.yml`, bound to `127.0.0.1:2358` |
| Unprivileged execution | Each concurrency slot has its own Linux user (uid 1500–1507); jobs run as that uid, so concurrent jobs cannot read each other's files or signal each other |
| Resource limits | `prlimit`: CPU seconds, address space (Python/C++), max processes 128, max file size 16 MB, 64 open files, no core dumps; JVM `-Xmx`, Node `--max-old-space-size`; wall-clock timeout with process-group kill and `pkill -U` cleanup |
| Output cap | 4 MB stdout per test, 16 KB stderr |
| No network | iptables owner-match rule rejects all egress from sandbox uids; the judge refuses to start if the rule cannot be installed (override: `JUDGE_ALLOW_NETWORK=1`, not recommended) |
| Filesystem | Read-only root FS; jobs in private `0700` dirs on a size-limited tmpfs, deleted after each job |
| Secrets | Child processes get a scrubbed environment (PATH, HOME, LANG only); `/proc/1/environ` is unreadable to sandbox users |
| Container hardening | `cap_drop: ALL` + only SETUID/SETGID/CHOWN/DAC_OVERRIDE/FOWNER/KILL/NET_ADMIN for the supervisor, `no-new-privileges`, `pids_limit`, `mem_limit`, `cpus` |
| Auth & abuse | `x-judge-token` shared secret (constant-time compare), bounded queue (HTTP 429 when full), max 100 tests / 128 KB source / 8 MB input per job |

Verified manually and by tests: network connect fails, reading `/proc/1/environ` fails, listing `/sandbox` fails, infinite loops → TLE, huge allocation → MLE.

Limits: this is process-level isolation inside one container (like many educational judges), not a VM. For hostile, high-traffic public deployments, run the judge on a dedicated host or VM, and consider gVisor (`runtime: runsc`) for the judge container.

## Hidden tests
- Public endpoints (`GET /api/problems/[id]`, the workspace page) include only sample tests and a hidden **count**.
- Submission results for hidden tests contain only `index, isSample, status, timeMs, memoryKb` — no input, expected output, stdout or stderr (a program could print its input). Error messages say “Failed on hidden test 5 of 8”.
- `GET /api/problems/[id]/testcases` is owner/admin only. Reference solutions and original HTML are stripped from public responses.
- E2E tests assert all of the above (`tests/e2e/custom-contest-workflow.spec.ts`).

## Authorization
- Every route handler authenticates server-side (`requireUser` / `requireAdmin`) — page-level redirects are only UX.
- `lib/access.ts` defines visibility: public non-draft problems/contests for everyone; private items only for their owner. Admins do **not** see other users' private problems. A private problem returns **404** (not 403) to others, so its existence isn't revealed.
- Making content public requires an explicit “I have permission to share” confirmation (`confirmRights`).
- On Supabase, run `supabase/rls.sql` so the auto-generated Data API can't bypass the app (RLS on, no policies).

## Accounts
- Passwords: bcrypt (cost 12). Sessions: 32-byte random token in an `httpOnly`, `SameSite=Lax`, `Secure` (production) cookie; only its SHA-256 is stored. Reset/verify tokens: hashed, single-use, expiring. Reset revokes all sessions.
- Login/signup/reset are rate-limited; forgot-password answers identically whether or not the account exists.
- Post-login redirects only accept same-site relative paths.

## Uploaded HTML / XSS
- Uploaded HTML is parsed as data (cheerio) and **never executed**. Scripts, styles, iframes, forms, event handlers are removed; statements are stored as Markdown.
- Markdown is rendered with react-markdown, which does not render raw HTML and strips `javascript:` URLs; links get `rel="noopener noreferrer nofollow"`.
- The original-HTML preview is sanitized with sanitize-html **and** shown in an `<iframe sandbox="">` with a CSP that blocks scripts and external loads. The owner-only `/original-html` endpoint sends a `sandbox` CSP header.
- Upload limits: 20 MB per request, 30 files, 2 MB per HTML; type checks by extension and content; ZIP bomb and path traversal protection (`lib/importer/zip.ts`, unit-tested).

## Input validation & limits
Zod schemas on every body/query (`lib/validation.ts`), 2 MB JSON body cap, 64 KB source cap, per-user rate limits on Run/Submit (12/min, Submit 6/min). The in-memory limiter is per process: on multi-instance hosting, put a shared limiter (e.g. Upstash/Redis) or the judge's queue limit in front.

## Headers
`X-Content-Type-Options`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy`, `Permissions-Policy` on all responses (`next.config.ts`).

## GitHub integration
See [GITHUB.md](GITHUB.md#security): AES-256-GCM encrypted tokens held server-side only, anti-CSRF `state`, narrowest classic scope (`repo`), token revoked on disconnect, tokens never in API responses (tested), per-user rate limits.

## Catalog and imports
Catalog data is factual metadata from an MIT-licensed dataset (no copied statements). Collection and company imports accept only slugs of problems that already exist, so an admin cannot create phantom catalog entries; user-created plans are private to their owner and only reference problems the user can see.
