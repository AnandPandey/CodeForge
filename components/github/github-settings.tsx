"use client";

import { useCallback, useEffect, useState } from "react";
import { AlertTriangle, CircleCheck, ExternalLink, GitBranch, LoaderCircle, Lock, RefreshCw, Unplug, Globe } from "lucide-react";
import { apiFetch, errorMessage } from "@/lib/client-api";
import { Button, Field, FormError, inputClass } from "@/components/ui/form";
import { Checkbox } from "@/components/ui/checkbox";
import { Label } from "@/components/ui/label";
import { formatRelative, nowMs } from "@/lib/format";
import { useConfirm } from "@/components/confirm";

type Status =
  | { configured: boolean; connected: false }
  | {
      configured: boolean;
      connected: true;
      account: string;
      repo: { fullName: string; private: boolean; branch: string; url: string } | null;
      settings: { autoSync: boolean; includeCustom: boolean };
      counts: { synced: number; failed: number; pending: number; acceptedTotal: number; notSynced: number };
      lastSyncedAt: string | null;
      failures: { id: string; language: string; path: string; error: string | null; attempts: number; updatedAt: string; problem: { slug: string; title: string } }[];
    };

type Repo = { fullName: string; owner: string; name: string; private: boolean };

export function GithubSettings({ flash }: { flash: { ok: boolean; text: string } | null }) {
  const [status, setStatus] = useState<Status | null>(null);
  const confirm = useConfirm();
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(flash?.ok ? flash.text : null);
  const [busy, setBusy] = useState<string | null>(null);
  const [repoMode, setRepoMode] = useState<"create" | "select">("create");
  const [name, setName] = useState("codeforge-solutions");
  const [visibility, setVisibility] = useState<"private" | "public">("private");
  const [repos, setRepos] = useState<Repo[] | null>(null);
  const [selected, setSelected] = useState("");

  const load = useCallback(async () => {
    try {
      setStatus(await apiFetch<Status>("/api/github/status"));
    } catch (err) {
      setError(errorMessage(err));
    }
  }, []);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  async function act(key: string, fn: () => Promise<void>) {
    setBusy(key);
    setError(null);
    setNotice(null);
    try {
      await fn();
      await load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(null);
    }
  }

  async function loadRepos() {
    await act("repos", async () => {
      const r = await apiFetch<{ repos: Repo[] }>("/api/github/repos");
      setRepos(r.repos);
      setSelected(r.repos[0]?.fullName ?? "");
    });
  }

  if (!status) return <p className="text-sm text-ink-muted">{error ?? "Loading…"}</p>;

  if (!status.configured) {
    return (
      <div className="rounded-xl border border-line bg-surface p-5 text-sm text-ink-2">
        <p className="font-medium text-ink">GitHub sync is not configured on this server.</p>
        <p className="mt-2 text-ink-muted">
          An administrator needs to register a GitHub OAuth App and set <code className="font-mono">GITHUB_CLIENT_ID</code>, <code className="font-mono">GITHUB_CLIENT_SECRET</code> and{" "}
          <code className="font-mono">GITHUB_TOKEN_ENCRYPTION_KEY</code>. See docs/GITHUB.md.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {flash && !flash.ok && <FormError message={flash.text} />}
      <FormError message={error} />
      {notice && <p className="rounded-md border border-line bg-surface-2 px-3 py-2 text-sm text-ink-2">{notice}</p>}

      {!status.connected ? (
        <div className="space-y-3 rounded-xl border border-line bg-surface p-5">
          <p className="text-sm text-ink-2">Connect your GitHub account to sync accepted solutions. CodeForge asks for the <code className="font-mono">repo</code> scope, which GitHub requires to write to private repositories. You can disconnect at any time; that also revokes the token.</p>
          <a href="/api/github/connect" className="inline-flex items-center gap-2 rounded-md bg-accent px-3 py-2 text-sm font-medium text-white hover:bg-accent-strong">
            <GitBranch className="size-4" aria-hidden /> Connect GitHub
          </a>
        </div>
      ) : (
        <>
          <section className="flex flex-wrap items-center gap-3 rounded-xl border border-line bg-surface p-5">
            <GitBranch className="size-5 text-ink-2" aria-hidden />
            <div className="min-w-0">
              <p className="text-sm font-medium text-ink">Connected as {status.account}</p>
              <p className="text-xs text-ink-muted">Token stored encrypted on the server.</p>
            </div>
            <Button variant="danger" className="ml-auto" disabled={busy !== null} onClick={async () => (await confirm({ title: "Disconnect GitHub?", description: "The token is revoked and sync records are deleted. Files already in your repository are not touched.", confirmLabel: "Disconnect", destructive: true })) && act("disconnect", async () => { await apiFetch("/api/github/disconnect", { method: "POST" }); setNotice("Disconnected."); })}>
              <Unplug className="size-4" aria-hidden /> Disconnect
            </Button>
          </section>

          <section className="space-y-4 rounded-xl border border-line bg-surface p-5">
            <h2 className="text-sm font-medium">Solutions repository</h2>
            {status.repo ? (
              <div className="flex flex-wrap items-center gap-3 text-sm">
                {status.repo.private ? <Lock className="size-4 text-ink-muted" aria-label="Private" /> : <Globe className="size-4 text-warning" aria-label="Public" />}
                <a href={status.repo.url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 text-accent hover:underline">{status.repo.fullName}<ExternalLink className="size-3.5" aria-hidden /></a>
                <span className="text-xs text-ink-muted">{status.repo.private ? "private" : "public"} · branch {status.repo.branch}</span>
              </div>
            ) : (
              <p className="text-sm text-ink-muted">No repository chosen yet.</p>
            )}
            <div className="flex gap-4 text-sm text-ink-2" role="radiogroup" aria-label="Repository option">
              {(["create", "select"] as const).map((m) => (
                <label key={m} className="flex items-center gap-2">
                  <input type="radio" name="repoMode" checked={repoMode === m} onChange={() => { setRepoMode(m); if (m === "select" && !repos) void loadRepos(); }} className="size-4 accent-[var(--color-accent)]" />
                  {m === "create" ? "Create a new repository" : "Use an existing repository"}
                </label>
              ))}
            </div>
            {repoMode === "create" ? (
              <div className="space-y-3">
                <Field label="Repository name" htmlFor="repo-name"><input id="repo-name" value={name} onChange={(e) => setName(e.target.value)} className={inputClass} /></Field>
                <div className="space-y-1.5 text-sm text-ink-2" role="radiogroup" aria-label="Visibility">
                  <label className="flex items-center gap-2"><input type="radio" name="vis" checked={visibility === "private"} onChange={() => setVisibility("private")} className="size-4 accent-[var(--color-accent)]" /> Private (recommended)</label>
                  <label className="flex items-center gap-2"><input type="radio" name="vis" checked={visibility === "public"} onChange={() => setVisibility("public")} className="size-4 accent-[var(--color-accent)]" /> Public — anyone can read your solutions</label>
                </div>
                {visibility === "public" && <p className="flex gap-2 rounded-md border border-warning/40 bg-warning/5 p-2.5 text-xs text-ink-2"><AlertTriangle className="size-4 shrink-0 text-warning" aria-hidden />Everything synced will be publicly visible, including the titles of custom contest problems unless you turn that off below.</p>}
                <Button disabled={busy !== null || !name.trim()} onClick={() => act("create", async () => {
                  const r = await apiFetch<{ repo: { fullName: string } }>("/api/github/repo", { method: "POST", body: { mode: "create", name: name.trim(), visibility } });
                  setNotice(`Created ${r.repo.fullName}.`);
                })}>{busy === "create" ? "Creating…" : "Create repository"}</Button>
              </div>
            ) : (
              <div className="space-y-3">
                {!repos ? (
                  <p className="text-sm text-ink-muted">{busy === "repos" ? "Loading your repositories…" : "Could not load repositories."}</p>
                ) : repos.length === 0 ? (
                  <p className="text-sm text-ink-muted">No repositories with push access were found.</p>
                ) : (
                  <Field label="Repository" htmlFor="repo-select">
                    <select id="repo-select" value={selected} onChange={(e) => setSelected(e.target.value)} className={inputClass}>
                      {repos.map((r) => <option key={r.fullName} value={r.fullName}>{r.fullName} ({r.private ? "private" : "public"})</option>)}
                    </select>
                  </Field>
                )}
                <Button disabled={busy !== null || !selected} onClick={() => act("select", async () => {
                  const [owner, n] = selected.split("/");
                  await apiFetch("/api/github/repo", { method: "POST", body: { mode: "select", owner, name: n } });
                  setNotice(`Using ${selected}.`);
                })}>Use this repository</Button>
              </div>
            )}
          </section>

          {status.repo && (
            <>
              <section className="space-y-3 rounded-xl border border-line bg-surface p-5">
                <h2 className="text-sm font-medium">Settings</h2>
                {([
                  ["autoSync", "Sync automatically when a submission is accepted"],
                  ["includeCustom", "Include solutions to custom / contest problems"],
                ] as const).map(([key, label]) => (
                  <div key={key} className="flex items-center gap-2">
                    <Checkbox id={`gh-${key}`} checked={status.settings[key]} disabled={busy !== null} onCheckedChange={(v) => act(key, async () => { await apiFetch("/api/github/settings", { method: "PATCH", body: { [key]: v === true } }); })} />
                    <Label htmlFor={`gh-${key}`} className="text-sm font-normal text-ink-2">{label}</Label>
                  </div>
                ))}
                {!status.repo.private && status.settings.includeCustom && <p className="text-xs text-warning">This repository is public: custom contest problem titles will be visible.</p>}
              </section>

              <section className="space-y-4 rounded-xl border border-line bg-surface p-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h2 className="text-sm font-medium">Sync status</h2>
                  <div className="flex gap-2">
                    {status.counts.failed + status.counts.pending > 0 && (
                      <Button variant="secondary" disabled={busy !== null} onClick={() => act("retry", async () => { const r = await apiFetch<SyncResult>("/api/github/sync", { method: "POST", body: { mode: "failed" } }); setNotice(summary(r)); })}>
                        {busy === "retry" ? <LoaderCircle className="size-4 animate-spin" aria-hidden /> : <RefreshCw className="size-4" aria-hidden />} Retry failed
                      </Button>
                    )}
                    <Button disabled={busy !== null} onClick={() => act("sync", async () => { const r = await apiFetch<SyncResult>("/api/github/sync", { method: "POST", body: { mode: "all" } }); setNotice(summary(r)); })}>
                      {busy === "sync" ? <LoaderCircle className="size-4 animate-spin" aria-hidden /> : <RefreshCw className="size-4" aria-hidden />} Sync past solutions
                    </Button>
                  </div>
                </div>
                <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4 text-sm">
                  {[
                    ["Accepted", status.counts.acceptedTotal],
                    ["Synced", status.counts.synced],
                    ["Not synced yet", status.counts.notSynced],
                    ["Failed", status.counts.failed],
                  ].map(([l, v]) => (
                    <div key={l} className="rounded-lg border border-line p-3"><dt className="text-xs text-ink-muted">{l}</dt><dd className="mt-1 text-lg font-semibold tabular-nums">{v}</dd></div>
                  ))}
                </dl>
                <p className="text-xs text-ink-muted">
                  {status.lastSyncedAt ? <><CircleCheck className="mr-1 inline size-3.5 text-good" aria-hidden />Last sync {formatRelative(new Date(status.lastSyncedAt), nowMs())}.</> : "Nothing synced yet."} One solution file is kept per problem and language; syncing again updates it in place.
                </p>
                {status.failures.length > 0 && (
                  <ul className="divide-y divide-line rounded-lg border border-critical/30">
                    {status.failures.map((f) => (
                      <li key={f.id} className="space-y-0.5 px-3 py-2 text-sm">
                        <p className="text-ink">{f.problem.title} <span className="text-xs text-ink-muted">({f.language.toLowerCase()}, {f.attempts} attempt{f.attempts === 1 ? "" : "s"})</span></p>
                        <p className="text-xs text-critical">{f.error ?? "Failed"}</p>
                      </li>
                    ))}
                  </ul>
                )}
              </section>
            </>
          )}
        </>
      )}
    </div>
  );
}

type SyncResult = { total: number; synced: number; unchanged: number; failed: number; errors: string[] };
function summary(r: SyncResult) {
  if (r.total === 0) return "Nothing to sync: every accepted solution is already in your repository.";
  const parts = [`${r.synced} updated`, `${r.unchanged} unchanged`];
  if (r.failed) parts.push(`${r.failed} failed${r.errors[0] ? ` — ${r.errors[0]}` : ""}`);
  return `Sync finished: ${parts.join(", ")}.`;
}
