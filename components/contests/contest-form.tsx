"use client";

import { useRouter } from "next/navigation";
import { useId, useState, type FormEvent } from "react";
import { ApiClientError, apiFetch, errorMessage } from "@/lib/client-api";
import { fromLocalInput, toLocalInput } from "@/lib/dates";
import { Button, ButtonLink, Field, FormError, inputClass } from "@/components/ui/form";

export type ContestFormValues = {
  id?: string;
  slug?: string;
  title: string;
  university: string | null;
  year: number | null;
  round: string | null;
  platform: string | null;
  url: string | null;
  description: string | null;
  startTime: Date | null;
  endTime: Date | null;
  visibility: "PRIVATE" | "PUBLIC";
};

export function ContestForm({ initial, isAdmin }: { initial?: ContestFormValues; isAdmin: boolean }) {
  const router = useRouter();
  const uid = useId();
  const fid = (name: string) => `${uid}${name}`;
  const editing = Boolean(initial?.id);
  const [form, setForm] = useState({
    title: initial?.title ?? "",
    slug: initial?.slug ?? "",
    university: initial?.university ?? "",
    year: initial?.year ? String(initial.year) : "",
    round: initial?.round ?? "",
    platform: initial?.platform ?? "",
    url: initial?.url ?? "",
    description: initial?.description ?? "",
    startTime: toLocalInput(initial?.startTime),
    endTime: toLocalInput(initial?.endTime),
    visibility: initial?.visibility ?? "PRIVATE",
  });
  const [confirmRights, setConfirmRights] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const set = (key: keyof typeof form) => (e: { target: { value: string } }) => setForm((f) => ({ ...f, [key]: e.target.value }));

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setFieldErrors({});
    const body = {
      title: form.title,
      ...(form.slug.trim() ? { slug: form.slug.trim() } : {}),
      university: form.university || null,
      year: form.year ? Number(form.year) : null,
      round: form.round || null,
      platform: form.platform || null,
      url: form.url.trim() || null,
      description: form.description || null,
      startTime: fromLocalInput(form.startTime),
      endTime: fromLocalInput(form.endTime),
      visibility: form.visibility,
      confirmRights,
    };
    try {
      const { contest } = await apiFetch<{ contest: { slug: string } }>(editing ? `/api/contests/${initial!.id}` : "/api/contests", {
        method: editing ? "PATCH" : "POST",
        body,
      });
      router.push(`/contests/${contest.slug}`);
      router.refresh();
    } catch (err) {
      setError(errorMessage(err));
      if (err instanceof ApiClientError) setFieldErrors(err.fieldErrors());
      setSaving(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-5 rounded-xl border border-line bg-surface p-5">
      <FormError message={error} />
      <div className="grid gap-5 sm:grid-cols-6">
        <Field label="Contest name" htmlFor={fid("title")} error={fieldErrors.title} className="sm:col-span-4">
          <input id={fid("title")} required maxLength={200} value={form.title} onChange={set("title")} placeholder="Inter-University Programming Contest 2025" className={inputClass} />
        </Field>
        <Field label="URL slug" htmlFor={fid("slug")} error={fieldErrors.slug} hint={editing ? undefined : "Blank = from name"} className="sm:col-span-2">
          <input id={fid("slug")} value={form.slug} onChange={set("slug")} className={inputClass} />
        </Field>
        <Field label="University" htmlFor={fid("university")} className="sm:col-span-3">
          <input id={fid("university")} value={form.university} onChange={set("university")} className={inputClass} />
        </Field>
        <Field label="Year" htmlFor={fid("year")} error={fieldErrors.year} className="sm:col-span-1">
          <input id={fid("year")} type="number" min={1950} max={2100} value={form.year} onChange={set("year")} className={inputClass} />
        </Field>
        <Field label="Round" htmlFor={fid("round")} className="sm:col-span-2">
          <input id={fid("round")} value={form.round} onChange={set("round")} placeholder="Qualifier, Final…" className={inputClass} />
        </Field>
        <Field label="Start" htmlFor={fid("start")} className="sm:col-span-3">
          <input id={fid("start")} type="datetime-local" value={form.startTime} onChange={set("startTime")} className={inputClass} />
        </Field>
        <Field label="End" htmlFor={fid("end")} error={fieldErrors.endTime} className="sm:col-span-3">
          <input id={fid("end")} type="datetime-local" value={form.endTime} onChange={set("endTime")} className={inputClass} />
        </Field>
        <Field label="Judge / platform" htmlFor={fid("platform")} className="sm:col-span-2">
          <input id={fid("platform")} value={form.platform} onChange={set("platform")} placeholder="DOMjudge, HackerRank…" className={inputClass} />
        </Field>
        <Field label="Original URL" htmlFor={fid("url")} error={fieldErrors.url} className="sm:col-span-4">
          <input id={fid("url")} type="url" value={form.url} onChange={set("url")} placeholder="https://" className={inputClass} />
        </Field>
        <Field label="Description" htmlFor={fid("description")} className="sm:col-span-6">
          <textarea id={fid("description")} rows={4} value={form.description} onChange={set("description")} className={inputClass} />
        </Field>
      </div>
      <fieldset className="space-y-2 text-sm">
        <legend className="mb-1 text-xs font-medium text-ink-2">Visibility</legend>
        <div className="flex flex-wrap gap-4">
          {(["PRIVATE", "PUBLIC"] as const).map((v) => (
            <label key={v} className="flex items-center gap-2 text-ink-2">
              <input type="radio" name="visibility" value={v} checked={form.visibility === v} onChange={set("visibility")} className="size-4 accent-[var(--color-accent)]" />
              {v === "PRIVATE" ? "Private archive — only you" : "Public — listed in the archive"}
            </label>
          ))}
        </div>
        {form.visibility === "PUBLIC" && !isAdmin && (
          <label className="flex items-start gap-2 rounded-md border border-line p-3 text-ink-2">
            <input type="checkbox" checked={confirmRights} onChange={(e) => setConfirmRights(e.target.checked)} className="mt-0.5 size-4 accent-[var(--color-accent)]" />
            <span>I have permission to distribute this contest&apos;s content publicly. (Problems keep their own visibility setting.)</span>
          </label>
        )}
      </fieldset>
      <div className="flex justify-end gap-2">
        <ButtonLink variant="ghost" href={editing ? `/contests/${initial!.slug}` : "/contests"}>Cancel</ButtonLink>
        <Button type="submit" disabled={saving}>{saving ? "Saving…" : editing ? "Save contest" : "Create contest"}</Button>
      </div>
    </form>
  );
}
