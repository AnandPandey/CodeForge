import { notFound } from "next/navigation";
import { requireUserPage } from "@/lib/auth";
import { getContest } from "@/lib/contests";
import { PageHeader } from "@/components/layout/page-header";
import { ContestForm } from "@/components/contests/contest-form";
import { DeleteButton } from "@/components/ui/delete-button";

export const metadata = { title: "Edit contest" };

export default async function EditContestPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const user = await requireUserPage(`/contests/${slug}/edit`);
  const contest = await getContest(user, slug);
  if (!contest || !contest.canEdit) notFound();
  return (
    <div className="mx-auto max-w-3xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        title="Edit contest"
        back={{ href: `/contests/${contest.slug}`, label: contest.title }}
        actions={<DeleteButton endpoint={`/api/contests/${contest.id}`} redirectTo="/contests" label="Delete contest" confirmText={`Delete "${contest.title}" and all ${contest.problems.length} of its problems, tests and submissions?`} />}
      />
      <ContestForm isAdmin={user.role === "ADMIN"} initial={contest} />
    </div>
  );
}
