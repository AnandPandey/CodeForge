import Link from "next/link";
import { NotebookPen } from "lucide-react";
import { prisma } from "@/lib/prisma";
import { requireUserPage } from "@/lib/auth";
import { formatRelative, nowMs } from "@/lib/format";
import { PageHeader } from "@/components/layout/page-header";
import { EmptyState } from "@/components/ui/empty-state";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import { Markdown } from "@/components/markdown";

export const metadata = { title: "Notes" };

export default async function NotesPage({ searchParams }: { searchParams: Promise<{ q?: string }> }) {
  const user = await requireUserPage("/notes");
  const q = (await searchParams).q?.trim().slice(0, 100) ?? "";
  const notes = await prisma.problemNote.findMany({
    where: {
      userId: user.id,
      ...(q ? { OR: [{ content: { contains: q, mode: "insensitive" } }, { problem: { title: { contains: q, mode: "insensitive" } } }] } : {}),
    },
    orderBy: { updatedAt: "desc" },
    include: { problem: { select: { slug: true, title: true, difficulty: true } } },
    take: 200,
  });
  const now = nowMs();
  return (
    <div className="mx-auto max-w-4xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        title="Notes"
        description="Your private notes, written from the Notes tab of each problem."
        actions={
          <form role="search">
            <input name="q" defaultValue={q} placeholder="Search notes" aria-label="Search notes" className="h-9 w-56 rounded-md border border-line bg-surface px-3 text-sm text-ink placeholder:text-ink-muted focus:border-accent focus:outline-none" />
          </form>
        }
      />
      {notes.length === 0 ? (
        <div className="rounded-xl border border-line bg-surface">
          <EmptyState icon={NotebookPen} title={q ? `No notes match “${q}”` : "No notes yet"}>Open a problem and use the Notes tab — notes autosave.</EmptyState>
        </div>
      ) : (
        <ul className="space-y-3">
          {notes.map((n) => (
            <li key={n.problemId} className="rounded-xl border border-line bg-surface p-4">
              <div className="mb-2 flex items-center justify-between gap-3">
                <Link href={`/problems/${n.problem.slug}`} className="font-medium text-ink hover:text-accent">{n.problem.title}</Link>
                <span className="flex items-center gap-3 text-xs text-ink-muted"><DifficultyBadge difficulty={n.problem.difficulty} />{formatRelative(n.updatedAt, now)}</span>
              </div>
              <Markdown className="line-clamp-6">{n.content}</Markdown>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
