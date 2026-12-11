import { json, route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { githubConfigured } from "@/lib/github/crypto";
import { acceptedSolutions } from "@/lib/github/sync";

/** Connection + sync status. Never includes the token. */
export const GET = route(async () => {
  const user = await requireUser();
  const configured = githubConfigured();
  const conn = await prisma.githubConnection.findUnique({
    where: { userId: user.id },
    select: { login: true, scopes: true, repoOwner: true, repoName: true, repoPrivate: true, repoBranch: true, autoSync: true, includeCustom: true, createdAt: true },
  });
  if (!conn) return json({ configured, connected: false });
  const [counts, failures, latest, accepted] = await Promise.all([
    prisma.githubSync.groupBy({ by: ["status"], where: { userId: user.id }, _count: true }),
    prisma.githubSync.findMany({
      where: { userId: user.id, status: "FAILED" },
      orderBy: { updatedAt: "desc" },
      take: 20,
      select: { id: true, language: true, path: true, error: true, attempts: true, updatedAt: true, problem: { select: { slug: true, title: true } } },
    }),
    prisma.githubSync.findFirst({ where: { userId: user.id, status: "SYNCED" }, orderBy: { syncedAt: "desc" }, select: { syncedAt: true } }),
    acceptedSolutions(user.id, { includeCustom: conn.includeCustom }),
  ]);
  const by = Object.fromEntries(counts.map((c) => [c.status, c._count]));
  const synced = by.SYNCED ?? 0;
  return json({
    configured,
    connected: true,
    account: conn.login,
    repo: conn.repoName ? { fullName: `${conn.repoOwner}/${conn.repoName}`, private: conn.repoPrivate, branch: conn.repoBranch, url: `https://github.com/${conn.repoOwner}/${conn.repoName}` } : null,
    settings: { autoSync: conn.autoSync, includeCustom: conn.includeCustom },
    counts: { synced, failed: by.FAILED ?? 0, pending: by.PENDING ?? 0, acceptedTotal: accepted.length, notSynced: Math.max(0, accepted.length - synced - (by.FAILED ?? 0) - (by.PENDING ?? 0)) },
    lastSyncedAt: latest?.syncedAt ?? null,
    failures,
  });
});
