# Deployment and free-infrastructure guide

CodeForge has three parts: the **Next.js app**, **PostgreSQL**, and the **judge**. The first two fit free tiers; the judge does not run on serverless platforms, so it needs a machine you control.

## 1. Fully local (recommended for personal use) — free
See the README quick start. Everything runs on your machine via Docker Compose + `npm run dev` (or `npm run build && npm start`).

## 2. Hosted app (Vercel) + Supabase + self-hosted judge

### Database: Supabase (free tier)
1. Create a project. In *Project Settings → Database* copy:
   - the **pooled** connection string (port 6543, `?pgbouncer=true`) → `DATABASE_URL`
   - the **direct** connection string (port 5432) → `DIRECT_URL` (used by `prisma migrate`, see `prisma.config.ts`)
2. `npx prisma migrate deploy` then `npm run db:seed` (from your machine, with those env vars).
3. Run `supabase/rls.sql` in the SQL editor (locks the auto-generated Data API).

### Auth: local or Supabase
- `AUTH_PROVIDER=local` works anywhere (no email delivery: reset/verify links go to the server log).
- `AUTH_PROVIDER=supabase` + `NEXT_PUBLIC_SUPABASE_URL` + `NEXT_PUBLIC_SUPABASE_ANON_KEY` for Supabase Auth with real emails. In Supabase *Auth → URL configuration* add `https://YOUR-APP/api/auth/callback` as a redirect URL. Users are mapped to CodeForge users by Supabase id/email on first request.

### App: Vercel (Hobby, free)
Import the GitHub repo, set the env vars from `.env.example` (`APP_URL`, `DATABASE_URL`, `DIRECT_URL`, `AUTH_PROVIDER`, `ADMIN_EMAILS`, `JUDGE_URL`, `JUDGE_API_TOKEN`). Build command: `npm run build` (runs `prisma generate` on install).

### Judge: any Docker host
The judge needs Docker with `NET_ADMIN` (for its firewall rule) and a long-running process — not available on Vercel/Netlify/serverless. Options:
- **Your own computer** exposed through a tunnel (e.g. Cloudflare Tunnel, free): fine for a class or study group.
- **Oracle Cloud Always Free** ARM VM (subject to Oracle's terms and availability), or any small VPS (paid, a few USD/month).

```bash
git clone … && cd CodeForge
JUDGE_API_TOKEN=<long-random-secret> docker compose up -d judge
```
Put it behind HTTPS (Caddy/Cloudflare) and set `JUDGE_URL=https://judge.example.com` and the same `JUDGE_API_TOKEN` in Vercel. Do not expose the judge without the token.

## Production checklist
The app refuses to start in production (`NODE_ENV=production`) unless these hold (see `lib/env-guard.ts`; `ALLOW_INSECURE_DEFAULTS=1` bypasses it only to test a production build locally):
- `JUDGE_API_TOKEN`: random, at least 16 characters, identical on the app and the judge. Generate with `openssl rand -hex 32`.
- `ADMIN_EMAILS`: your real email, not `admin@codeforge.local`.
- `DATABASE_URL`: not the development `codeforge:codeforge` credential.
- Warnings (not errors): `APP_URL`/`JUDGE_URL` still on localhost; GitHub variables only partly set.

On the judge host also set `JUDGE_PRODUCTION=1` so the judge itself refuses a weak token, and keep it behind HTTPS.

## Limits you will hit (be realistic)
- **Vercel Hobby**: serverless functions have a maximum duration (check the current plan limits). A Submit waits for the judge synchronously; big test sets in Java can take several seconds. Keep test suites reasonable, or self-host the app (`npm start` on the same VM as the judge) to avoid timeouts. Cold starts add ~1 s to the first request. Hobby is for non-commercial use.
- **Supabase free**: limited database size (currently 500 MB) and projects pause after a period of inactivity; check current quotas. Curated content uses ~20 MB; uploaded tests count toward the limit.
- **Judge throughput**: one container runs `JUDGE_CONCURRENCY` jobs at once (default 2, max 8) and queues up to 32; more load returns “judge busy”. Scale by giving the container more CPUs and raising concurrency, or by running more judge hosts behind a load balancer.
- **Rate limiting** is in-memory per instance; on Vercel each instance counts separately.

There is no free, unlimited production hosting for an online judge. If a component can't be hosted free, the fully local setup still provides every feature.

## Troubleshooting
| Symptom | Fix |
| --- | --- |
| “Judge service unreachable” | `docker compose ps`, `docker compose logs judge`; check `JUDGE_URL` |
| Judge exits with “could not install firewall rules” | Container needs `NET_ADMIN` (already in compose). On restricted hosts set `JUDGE_ALLOW_NETWORK=1` only if you accept sandboxed code having network access |
| Every Java run is TLE | Host is overloaded; Java gets 2× the time limit + 0.5 s already. Lower `JUDGE_CONCURRENCY` |
| `P1001 Can't reach database` | `docker compose up -d db`; port is **5433** locally |
| Dev server hangs compiling CSS | Make sure `app/globals.css` keeps `source(none)` + explicit `@source` lines (Tailwind must not scan `content/built/*.json`) |
| 429 errors while testing | Rate limits are 50× looser in development; restart the dev server to reset counters |
