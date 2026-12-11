import { requireUserPage } from "@/lib/auth";
import { PageHeader } from "@/components/layout/page-header";
import { GithubSettings } from "@/components/github/github-settings";

export const metadata = { title: "GitHub sync" };

export default async function GithubSettingsPage({ searchParams }: { searchParams: Promise<{ connected?: string; error?: string }> }) {
  await requireUserPage("/settings/github");
  const sp = await searchParams;
  return (
    <div className="mx-auto max-w-3xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        title="GitHub sync"
        description="Push your accepted solutions to a GitHub repository, organized by topic and problem, with a generated README. Your GitHub token is stored encrypted on the server and never sent to your browser."
      />
      <GithubSettings flash={sp.connected ? { ok: true, text: "GitHub connected." } : sp.error ? { ok: false, text: ERRORS[sp.error] ?? "Something went wrong connecting to GitHub." } : null} />
    </div>
  );
}

const ERRORS: Record<string, string> = {
  state: "The sign-in attempt could not be verified (the link expired or was opened in another browser). Try connecting again.",
  denied: "You declined the GitHub authorization.",
  no_code: "GitHub did not return an authorization code. Try connecting again.",
  not_configured: "GitHub integration is not configured on this server.",
  github: "GitHub rejected the connection. Try again.",
  failed: "Connecting to GitHub failed. Try again, and check the server logs if it keeps happening.",
};
