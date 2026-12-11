import "server-only";
import { prisma } from "@/lib/prisma";
import { decryptToken } from "./crypto";
import { GithubError } from "./api";
import { commitFiles, type FileChange, type RepoRef } from "./commit";
import { problemDir, problemReadme, rootReadme, solutionPath, type IndexEntry, type SyncLanguage, type SyncProblem, type SyncSolution } from "./files";

export class SyncConfigError extends Error {}

type Accepted = {
  submissionId: string;
  problemId: string;
  language: SyncLanguage;
  code: string;
  timeMs: number | null;
  memoryKb: number | null;
  acceptedAt: Date;
  problem: SyncProblem;
};

export async function getConnection(userId: string) {
  return prisma.githubConnection.findUnique({ where: { userId } });
}

export function repoOf(c: { repoOwner: string | null; repoName: string | null; repoBranch: string | null }): RepoRef | null {
  return c.repoOwner && c.repoName ? { owner: c.repoOwner, name: c.repoName, branch: c.repoBranch ?? "main" } : null;
}

/** The newest ACCEPTED submission per (problem, language) for a user. Custom problems are skipped when excluded. */
export async function acceptedSolutions(userId: string, opts: { includeCustom: boolean; problemId?: string }): Promise<Accepted[]> {
  const rows = await prisma.submission.findMany({
    where: {
      userId,
      kind: "SUBMIT",
      status: "ACCEPTED",
      ...(opts.problemId ? { problemId: opts.problemId } : {}),
      ...(opts.includeCustom ? {} : { problem: { source: "CURATED" } }),
    },
    orderBy: [{ createdAt: "desc" }],
    select: {
      id: true,
      problemId: true,
      language: true,
      code: true,
      timeMs: true,
      memoryKb: true,
      createdAt: true,
      problem: {
        select: {
          slug: true,
          title: true,
          difficulty: true,
          source: true,
          mode: true,
          externalUrl: true,
          difficultyEstimated: true,
          topics: { orderBy: { topic: { order: "asc" } }, take: 1, select: { topic: { select: { slug: true, name: true } } } },
          contest: { select: { slug: true, title: true, university: true, year: true } },
        },
      },
    },
  });
  const seen = new Set<string>();
  const out: Accepted[] = [];
  for (const r of rows) {
    const key = `${r.problemId}:${r.language}`;
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({
      submissionId: r.id,
      problemId: r.problemId,
      language: r.language as SyncLanguage,
      code: r.code,
      timeMs: r.timeMs,
      memoryKb: r.memoryKb,
      acceptedAt: r.createdAt,
      problem: {
        slug: r.problem.slug,
        title: r.problem.title,
        difficulty: r.problem.difficulty,
        source: r.problem.source,
        mode: r.problem.mode,
        externalUrl: r.problem.externalUrl,
        difficultyEstimated: r.problem.difficultyEstimated,
        topic: r.problem.topics[0]?.topic ?? null,
        contest: r.problem.contest,
      },
    });
  }
  return out;
}

export type SyncResult = { total: number; synced: number; unchanged: number; failed: number; commits: string[]; errors: string[] };

const CHUNK_PROBLEMS = 40;

/**
 * Syncs the given accepted solutions (plus each touched problem's README and the
 * root index) to the user's repository. One commit per chunk of problems.
 * Records per-file status in GithubSync so failures can be shown and retried.
 */
export async function syncAccepted(userId: string, targets: Accepted[], opts: { includeCustom: boolean }): Promise<SyncResult> {
  const conn = await getConnection(userId);
  if (!conn) throw new SyncConfigError("GitHub is not connected");
  const repo = repoOf(conn);
  if (!repo) throw new SyncConfigError("Choose or create a solutions repository first");
  const result: SyncResult = { total: targets.length, synced: 0, unchanged: 0, failed: 0, commits: [], errors: [] };
  if (!targets.length) return result;
  const token = decryptToken(conn.tokenEncrypted);

  // Everything accepted (to render complete per-problem READMEs and the root index).
  const all = await acceptedSolutions(userId, { includeCustom: opts.includeCustom });
  const byProblem = new Map<string, Accepted[]>();
  for (const a of all) byProblem.set(a.problemId, [...(byProblem.get(a.problemId) ?? []), a]);
  const syncedBefore = await prisma.githubSync.findMany({ where: { userId, status: "SYNCED" }, select: { problemId: true, language: true } });

  const touched = [...new Set(targets.map((t) => t.problemId))];
  for (let i = 0; i < touched.length; i += CHUNK_PROBLEMS) {
    const ids = touched.slice(i, i + CHUNK_PROBLEMS);
    const chunk = targets.filter((t) => ids.includes(t.problemId));
    const files: FileChange[] = [];
    for (const t of chunk) files.push({ path: solutionPath(t.problem, t.language), content: t.code.endsWith("\n") ? t.code : t.code + "\n" });
    for (const id of ids) {
      const sols = byProblem.get(id) ?? [];
      const problem = sols[0]?.problem ?? chunk.find((c) => c.problemId === id)!.problem;
      const solutions: SyncSolution[] = sols.map((s) => ({ language: s.language, code: s.code, timeMs: s.timeMs, memoryKb: s.memoryKb, acceptedAt: s.acceptedAt }));
      files.push({ path: `${problemDir(problem)}/README.md`, content: problemReadme(problem, solutions) });
    }
    // Root index: every problem that is synced or part of this batch, with its languages.
    const doneKeys = new Set(syncedBefore.map((s) => `${s.problemId}:${s.language}`));
    for (const t of targets) doneKeys.add(`${t.problemId}:${t.language}`);
    const entries: IndexEntry[] = [...byProblem.entries()]
      .map(([problemId, sols]) => ({ problem: sols[0].problem, languages: sols.filter((s) => doneKeys.has(`${problemId}:${s.language}`)).map((s) => s.language) }))
      .filter((e) => e.languages.length > 0);
    files.push({ path: "README.md", content: rootReadme(conn.login, entries) });

    const now = new Date();
    await Promise.all(
      chunk.map((t) =>
        prisma.githubSync.upsert({
          where: { userId_problemId_language: { userId, problemId: t.problemId, language: t.language } },
          create: { userId, problemId: t.problemId, language: t.language, submissionId: t.submissionId, path: solutionPath(t.problem, t.language), status: "PENDING", attempts: 1 },
          update: { submissionId: t.submissionId, path: solutionPath(t.problem, t.language), status: "PENDING", error: null, attempts: { increment: 1 } },
        }),
      ),
    );
    try {
      const { commitSha, changed } = await commitFiles(token, repo, files, chunk.length === 1 ? `Add ${chunk[0].problem.title} (${chunk[0].language.toLowerCase()})` : `Sync ${chunk.length} solutions from CodeForge`);
      await prisma.githubSync.updateMany({
        where: { userId, OR: chunk.map((t) => ({ problemId: t.problemId, language: t.language })) },
        data: { status: "SYNCED", error: null, syncedAt: now, ...(commitSha ? { commitSha } : {}) },
      });
      if (commitSha) result.commits.push(commitSha);
      if (changed) result.synced += chunk.length;
      else result.unchanged += chunk.length;
    } catch (err) {
      const message = err instanceof GithubError ? err.message : `Unexpected error: ${(err as Error).message}`;
      await prisma.githubSync.updateMany({
        where: { userId, OR: chunk.map((t) => ({ problemId: t.problemId, language: t.language })) },
        data: { status: "FAILED", error: message.slice(0, 500) },
      });
      result.failed += chunk.length;
      result.errors.push(message);
      if (err instanceof GithubError && (err.kind === "auth" || err.kind === "rate_limit")) break;
    }
  }
  return result;
}

/** Auto-sync hook: called after an accepted submission. Never throws. */
export async function autoSyncSubmission(userId: string, problemId: string): Promise<void> {
  try {
    const conn = await getConnection(userId);
    if (!conn?.autoSync || !repoOf(conn)) return;
    const targets = await acceptedSolutions(userId, { includeCustom: conn.includeCustom, problemId });
    await syncAccepted(userId, targets, { includeCustom: conn.includeCustom });
  } catch (err) {
    console.error("[github] auto-sync failed", (err as Error).message);
  }
}

/** Manual sync of past accepted solutions: everything, or only the failed ones. */
export async function syncPast(userId: string, mode: "all" | "failed"): Promise<SyncResult> {
  const conn = await getConnection(userId);
  if (!conn) throw new SyncConfigError("GitHub is not connected");
  let targets = await acceptedSolutions(userId, { includeCustom: conn.includeCustom });
  if (mode === "failed") {
    const failed = await prisma.githubSync.findMany({ where: { userId, status: { in: ["FAILED", "PENDING"] } }, select: { problemId: true, language: true } });
    const keys = new Set(failed.map((f) => `${f.problemId}:${f.language}`));
    targets = targets.filter((t) => keys.has(`${t.problemId}:${t.language}`));
  } else {
    // Skip files already synced from the same submission.
    const done = await prisma.githubSync.findMany({ where: { userId, status: "SYNCED" }, select: { problemId: true, language: true, submissionId: true } });
    const keys = new Set(done.map((d) => `${d.problemId}:${d.language}:${d.submissionId}`));
    targets = targets.filter((t) => !keys.has(`${t.problemId}:${t.language}:${t.submissionId}`));
  }
  return syncAccepted(userId, targets, { includeCustom: conn.includeCustom });
}
