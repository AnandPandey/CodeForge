"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { CircleCheck } from "lucide-react";
import { apiFetch, errorMessage } from "@/lib/client-api";
import { LANGUAGES } from "@/constants/languages";
import { Button, Field, FormError, inputClass } from "@/components/ui/form";

export function ProfileForm({ user, localAuth }: { user: { name: string | null; username: string | null; bio: string | null; preferredLanguage: string }; localAuth: boolean }) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  async function save(body: Record<string, unknown>, msg: string, form?: HTMLFormElement) {
    setBusy(true);
    setError(null);
    setOk(null);
    try {
      await apiFetch("/api/profile", { method: "PATCH", body });
      setOk(msg);
      form?.reset();
      router.refresh();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="space-y-6">
      <FormError message={error} />
      {ok && <p className="inline-flex items-center gap-1.5 text-sm text-ink-2"><CircleCheck className="size-4 text-good" aria-hidden />{ok}</p>}
      <form
        className="space-y-4 rounded-xl border border-line bg-surface p-5"
        onSubmit={(e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget);
          void save({ name: f.get("name"), username: (f.get("username") as string) || null, bio: (f.get("bio") as string) || null, preferredLanguage: f.get("lang") }, "Profile saved");
        }}
      >
        <h2 className="text-sm font-medium">Profile</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Name" htmlFor="name"><input id="name" name="name" defaultValue={user.name ?? ""} required className={inputClass} /></Field>
          <Field label="Username" htmlFor="username" hint="Optional, 3–30 lowercase letters, digits or _"><input id="username" name="username" defaultValue={user.username ?? ""} className={inputClass} /></Field>
          <Field label="Preferred language" htmlFor="lang">
            <select id="lang" name="lang" defaultValue={user.preferredLanguage} className={inputClass}>
              {LANGUAGES.map((l) => <option key={l.id} value={l.id}>{l.label}</option>)}
            </select>
          </Field>
          <Field label="Bio" htmlFor="bio" className="sm:col-span-2"><textarea id="bio" name="bio" rows={3} defaultValue={user.bio ?? ""} maxLength={500} className={inputClass} /></Field>
        </div>
        <div className="flex justify-end"><Button type="submit" disabled={busy}>Save profile</Button></div>
      </form>
      {localAuth && (
        <form
          id="settings"
          className="space-y-4 rounded-xl border border-line bg-surface p-5"
          onSubmit={(e) => {
            e.preventDefault();
            const f = new FormData(e.currentTarget);
            if (f.get("newPassword") !== f.get("confirm")) return setError("New passwords do not match");
            void save({ currentPassword: f.get("currentPassword"), newPassword: f.get("newPassword") }, "Password changed", e.currentTarget);
          }}
        >
          <h2 className="text-sm font-medium">Change password</h2>
          <div className="grid gap-4 sm:grid-cols-3">
            <Field label="Current password" htmlFor="cur"><input id="cur" name="currentPassword" type="password" autoComplete="current-password" required className={inputClass} /></Field>
            <Field label="New password" htmlFor="np"><input id="np" name="newPassword" type="password" autoComplete="new-password" minLength={8} required className={inputClass} /></Field>
            <Field label="Confirm" htmlFor="cp"><input id="cp" name="confirm" type="password" autoComplete="new-password" required className={inputClass} /></Field>
          </div>
          <div className="flex justify-end"><Button type="submit" variant="secondary" disabled={busy}>Change password</Button></div>
        </form>
      )}
    </div>
  );
}
