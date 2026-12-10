import type { Metadata } from "next";
import { requireUserPage } from "@/lib/auth";
import { getEditorLookups } from "@/lib/editor-data";
import { PageHeader } from "@/components/layout/page-header";
import { Importer } from "@/components/import/importer";

export const metadata: Metadata = { title: "Import contest problems" };

export default async function ImportPage({ searchParams }: { searchParams: Promise<{ contest?: string }> }) {
  const user = await requireUserPage("/import");
  const { contest } = await searchParams;
  const { contests, topics } = await getEditorLookups(user);
  return (
    <div className="mx-auto max-w-5xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        back={{ href: "/contests", label: "Contest Archive" }}
        title="Import contest problems"
        description="Upload problem pages saved from your university judge (.html / .htm), or a .zip with the HTML and test files. Everything is parsed on the server, never executed, and you review each problem before it is saved."
      />
      <Importer contests={contests} topics={topics} isAdmin={user.role === "ADMIN"} defaultContestId={contests.find((c) => c.id === contest || c.slug === contest)?.id ?? ""} />
    </div>
  );
}
