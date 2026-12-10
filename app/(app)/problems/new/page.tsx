import type { Metadata } from "next";
import { FileUp } from "lucide-react";
import { requireUserPage } from "@/lib/auth";
import { getEditorLookups } from "@/lib/editor-data";
import { PageHeader } from "@/components/layout/page-header";
import { blankProblem, ProblemForm } from "@/components/problems/problem-form";
import { ButtonLink } from "@/components/ui/form";

export const metadata: Metadata = { title: "New problem" };

export default async function NewProblemPage({ searchParams }: { searchParams: Promise<{ contest?: string }> }) {
  const user = await requireUserPage("/problems/new");
  const { contest } = await searchParams;
  const { contests, topics } = await getEditorLookups(user);
  const contestId = contests.find((c) => c.id === contest || c.slug === contest)?.id ?? null;
  return (
    <div className="mx-auto max-w-4xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        title="New problem"
        description="Write a problem by hand. You can add test cases after creating it."
        back={{ href: "/problems", label: "Problems" }}
        actions={<ButtonLink variant="secondary" href={`/import${contestId ? `?contest=${contestId}` : ""}`}><FileUp className="size-4" aria-hidden />Import from HTML instead</ButtonLink>}
      />
      <ProblemForm editing={false} initial={blankProblem(contestId)} contests={contests} topics={topics} isAdmin={user.role === "ADMIN"} cancelHref="/problems" />
    </div>
  );
}
