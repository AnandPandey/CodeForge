"use client";

import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { FileUp } from "lucide-react";
import { apiFetch, errorMessage } from "@/lib/client-api";
import { Button, Field, FormError, inputClass, monoInputClass } from "@/components/ui/form";

type Topic = { id: string; slug: string; name: string; description: string; order: number; prerequisites: string[]; _count: { problems: number } };

export function TopicManager({ topics }: { topics: Topic[] }) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [editing, setEditing] = useState<string | null>(null);
  async function save(e: React.FormEvent<HTMLFormElement>, id?: string) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    setError(null);
    try {
      await apiFetch(id ? `/api/admin/topics/${id}` : "/api/admin/topics", {
        method: id ? "PATCH" : "POST",
        body: {
          slug: f.get("slug"),
          name: f.get("name"),
          description: f.get("description"),
          order: Number(f.get("order")) || 0,
          prerequisites: String(f.get("prerequisites") ?? "").split(",").map((s) => s.trim()).filter(Boolean),
        },
      });
      setEditing(null);
      if (!id) e.currentTarget.reset();
      router.refresh();
    } catch (err) {
      setError(errorMessage(err));
    }
  }
  async function remove(t: Topic) {
    if (!window.confirm(`Delete topic "${t.name}"? Problems keep existing but lose this topic.`)) return;
    try {
      await apiFetch(`/api/admin/topics/${t.id}`, { method: "DELETE" });
      router.refresh();
    } catch (err) {
      setError(errorMessage(err));
    }
  }
  const fields = (t?: Topic) => (
    <div className="grid gap-2 sm:grid-cols-6">
      <input name="name" defaultValue={t?.name} placeholder="Name" required className={`${inputClass} sm:col-span-2`} aria-label="Name" />
      <input name="slug" defaultValue={t?.slug} placeholder="slug" required className={`${inputClass} sm:col-span-2`} aria-label="Slug" />
      <input name="order" type="number" defaultValue={t?.order ?? 0} className={inputClass} aria-label="Order" />
      <input name="prerequisites" defaultValue={t?.prerequisites.join(", ")} placeholder="prereq slugs" className={inputClass} aria-label="Prerequisites" />
      <textarea name="description" defaultValue={t?.description} placeholder="Description" required rows={2} className={`${inputClass} sm:col-span-6`} aria-label="Description" />
    </div>
  );
  return (
    <div className="space-y-3">
      <FormError message={error} />
      <ul className="divide-y divide-line rounded-lg border border-line">
        {topics.map((t) => (
          <li key={t.id} className="px-3 py-2 text-sm">
            {editing === t.id ? (
              <form onSubmit={(e) => save(e, t.id)} className="space-y-2">
                {fields(t)}
                <div className="flex justify-end gap-2"><Button variant="ghost" onClick={() => setEditing(null)}>Cancel</Button><Button type="submit">Save</Button></div>
              </form>
            ) : (
              <div className="flex items-center gap-3">
                <span className="w-6 text-xs tabular-nums text-ink-muted">{t.order}</span>
                <span className="text-ink">{t.name}</span>
                <span className="text-xs text-ink-muted">{t.slug} · {t._count.problems} problems</span>
                <div className="ml-auto flex gap-1">
                  <Button variant="ghost" className="py-1 text-xs" onClick={() => setEditing(t.id)}>Edit</Button>
                  <Button variant="ghost" className="py-1 text-xs" onClick={() => remove(t)}>Delete</Button>
                </div>
              </div>
            )}
          </li>
        ))}
      </ul>
      <form onSubmit={(e) => save(e)} className="space-y-2 rounded-lg border border-line p-3">
        <p className="text-xs font-medium text-ink-2">New topic</p>
        {fields()}
        <div className="flex justify-end"><Button type="submit" variant="secondary">Add topic</Button></div>
      </form>
    </div>
  );
}

export function DatasetImport() {
  const ref = useRef<HTMLInputElement>(null);
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<string | null>(null);
  async function upload(file: File) {
    setBusy(true);
    setResult(null);
    const fd = new FormData();
    fd.set("file", file);
    const res = await fetch("/api/admin/import", { method: "POST", body: fd });
    const data = await res.json().catch(() => null);
    setBusy(false);
    if (!res.ok) return setResult(data?.error?.message ?? "Import failed");
    setResult(`${data.created} created, ${data.updated} updated${data.errors.length ? `; errors: ${data.errors.join("; ")}` : ""}`);
    router.refresh();
  }
  return (
    <div className="space-y-2">
      <p className="text-xs text-ink-muted">
        Upload a JSON dataset in the same format as <code className="font-mono">content/problems.json</code>. Problems are upserted by slug as public curated problems, with all their tests (hidden tests never leave the server).
      </p>
      <Button variant="secondary" disabled={busy} onClick={() => ref.current?.click()}><FileUp className="size-4" aria-hidden />{busy ? "Importing…" : "Import dataset"}</Button>
      <input ref={ref} type="file" accept=".json" className="sr-only" onChange={(e) => { const f = e.target.files?.[0]; if (f) void upload(f); e.target.value = ""; }} />
      {result && <p className="text-sm text-ink-2">{result}</p>}
    </div>
  );
}

const PLAN_EXAMPLE = `{
  "slug": "graphs-week",
  "name": "Graphs Week",
  "description": "Seven days of graph problems.",
  "platform": true,
  "items": [
    { "section": "Day 1", "problem": "island-count" },
    { "section": "Day 2", "title": "Clone Graph", "difficulty": "MEDIUM", "url": "https://leetcode.com/problems/clone-graph/" }
  ]
}`;

export function PlanCreator() {
  const router = useRouter();
  const [text, setText] = useState(PLAN_EXAMPLE);
  const [msg, setMsg] = useState<string | null>(null);
  async function submit() {
    setMsg(null);
    let body: unknown;
    try {
      body = JSON.parse(text);
    } catch {
      return setMsg("Not valid JSON");
    }
    try {
      const { plan } = await apiFetch<{ plan: { slug: string } }>("/api/admin/plans", { method: "POST", body });
      setMsg(`Saved plan “${plan.slug}”.`);
      router.refresh();
    } catch (err) {
      setMsg(errorMessage(err));
    }
  }
  return (
    <div className="space-y-2">
      <Field label="Plan JSON" htmlFor="plan-json" hint="Items reference local problems by slug, or external problems by title + difficulty + url. Re-saving a slug replaces its items.">
        <textarea id="plan-json" rows={12} value={text} onChange={(e) => setText(e.target.value)} spellCheck={false} className={monoInputClass} />
      </Field>
      <div className="flex items-center justify-end gap-3">
        {msg && <span className="text-sm text-ink-2">{msg}</span>}
        <Button variant="secondary" onClick={submit}>Save plan</Button>
      </div>
    </div>
  );
}
