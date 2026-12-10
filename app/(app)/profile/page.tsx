import { requireUserPage } from "@/lib/auth";
import { AUTH_PROVIDER } from "@/lib/auth/config";
import { getProgress } from "@/lib/progress";
import { formatDate } from "@/lib/format";
import { PageHeader } from "@/components/layout/page-header";
import { ProfileForm } from "@/components/profile-form";

export const metadata = { title: "Profile" };

export default async function ProfilePage() {
  const user = await requireUserPage("/profile");
  const p = await getProgress(user);
  const stats = [
    ["Solved", p.solvedProblems],
    ["Submissions", p.totalSubmissions],
    ["Current streak", `${p.streak}d`],
    ["Longest streak", `${p.longestStreak}d`],
  ];
  return (
    <div className="mx-auto max-w-3xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        title={user.name ?? "Profile"}
        description={
          <span>
            {user.email} · {user.emailVerified ? "email verified" : "email not verified"} · member since {formatDate(user.createdAt)}
            {user.role === "ADMIN" && " · admin"}
          </span>
        }
      />
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {stats.map(([label, v]) => (
          <div key={label} className="rounded-xl border border-line bg-surface p-4">
            <p className="text-xs text-ink-muted">{label}</p>
            <p className="mt-1 text-xl font-semibold tabular-nums">{v}</p>
          </div>
        ))}
      </div>
      <ProfileForm user={user} localAuth={AUTH_PROVIDER === "local"} />
    </div>
  );
}
