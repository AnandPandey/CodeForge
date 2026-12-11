# GitHub solution sync

CodeForge can push your accepted solutions to a GitHub repository, organized by topic and problem, with a generated README. It uses the real GitHub API (OAuth App + REST). Nothing is simulated.

## What users get

- **Connect / disconnect** from *Account menu → GitHub sync*. Disconnecting revokes the token at GitHub (best effort) and deletes the token and sync records here. Files already in your repository are never touched.
- **Repository**: create a new dedicated repository (**private by default**; public is an explicit choice with a warning) or pick an existing one you can push to.
- **Automatic sync**: when enabled, every accepted *Submit* is pushed right after the verdict.
- **Manual sync**: *Sync past solutions* pushes every accepted solution not yet synced; *Retry failed* re-tries failures.
- **Status**: counts of accepted / synced / not synced / failed, last sync time, and per-file error messages.
- **Settings**: auto-sync on/off; include custom/contest problems on/off (their titles appear in the repo, which matters for public repos).

## Repository layout

```
README.md                                  generated index of everything synced
<topic>/<problem>/solution.py|.cpp|.js     one file per language
<topic>/<problem>/Solution.java            (Main.java for stdin/stdout problems)
<topic>/<problem>/README.md                difficulty, topic, link, runtime/memory from the judge
contests/<contest>/<problem>/...           custom problems that belong to a contest
custom/<problem>/...                       other custom problems
```

Files are written with the Git Data API (blobs → tree → commit → ref), so **all files of a sync go in one commit**, and existing paths are **updated in place**. If nothing changed, no commit is made. If the branch moved during the sync, the commit is rebuilt once on the new head. One file is kept per problem and language: the newest accepted submission.

## Operator setup

1. Register a GitHub OAuth App: <https://github.com/settings/developers> → *OAuth Apps* → *New OAuth App*.
   - Homepage URL: your `APP_URL` (e.g. `http://localhost:3000`)
   - Authorization callback URL: `APP_URL/api/github/callback`
2. Put these in `.env` (never commit them):
   ```
   GITHUB_CLIENT_ID=...
   GITHUB_CLIENT_SECRET=...
   GITHUB_TOKEN_ENCRYPTION_KEY=...   # openssl rand -base64 32   (32 bytes, base64 or hex)
   ```
3. Restart the app. The *GitHub sync* page shows "not configured" until all three are set.

`APP_URL` must match the callback URL exactly. Back up the encryption key: without it stored tokens cannot be decrypted (users just reconnect).

## Security

- OAuth scope is `repo`, the narrowest classic-OAuth scope that can write to private repositories. (A GitHub App could be finer-grained, but the requirement here was an OAuth integration.)
- Anti-CSRF `state` is a random value in an httpOnly cookie, compared in constant time in the callback; a missing or forged state is rejected.
- Tokens are encrypted with AES-256-GCM (`lib/github/crypto.ts`, format `v1.iv.tag.ciphertext`) using `GITHUB_TOKEN_ENCRYPTION_KEY`, stored server-side only, and decrypted only inside server code that calls GitHub. API responses never contain the token (tested).
- A revoked/expired token surfaces as a clear "reconnect" error on the affected rows; rate limits surface as "try again in a few minutes".
- Sync endpoints are authenticated, per-user and rate limited. Auto-sync runs after the response (`after()`), so a slow GitHub never delays a verdict.

## Testing

- Unit tests (`tests/unit/github.test.ts`): encryption (round-trip, tamper, wrong/missing key), OAuth URL and code exchange, error mapping, layout/README generation, and the commit engine against an in-memory fake of the Git Data API (single commit, in-place update, no-op, empty repo, retry).
- Live check (`scripts/github-live-check.ts`): runs the same code against the real GitHub API with a throwaway private repository.
  `GITHUB_TEST_TOKEN=<token with repo scope> npx tsx scripts/github-live-check.ts`
- End-to-end (`tests/e2e/github-sync.spec.ts`): the running app + real GitHub: auto-sync, in-place update, manual sync, revoked-token failure and retry, disconnect. Needs `GITHUB_TEST_TOKEN` and `GITHUB_TEST_REPO=owner/name`.

**What is not covered by an automated test:** the browser redirect to github.com and back (it needs a registered OAuth App and a human to authorize). The callback's state check and code exchange are unit-tested; the full redirect should be tried once by hand after registering the app.
