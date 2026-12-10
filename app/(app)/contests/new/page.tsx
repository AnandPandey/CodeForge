import { requireUserPage } from "@/lib/auth";
import { PageHeader } from "@/components/layout/page-header";
import { ContestForm } from "@/components/contests/contest-form";

export const metadata = { title: "New contest" };

export default async function NewContestPage() {
  const user = await requireUserPage("/contests/new");
  return (
    <div className="mx-auto max-w-3xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader title="New contest" back={{ href: "/contests", label: "Contest Archive" }} description="Create the contest first, then import its problem pages." />
      <ContestForm isAdmin={user.role === "ADMIN"} />
    </div>
  );
}
