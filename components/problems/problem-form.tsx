"use client";

import { useRouter } from "next/navigation";
import { useId, useState, type FormEvent, type ReactNode } from "react";
import { CircleCheck, TriangleAlert } from "lucide-react";
import { ApiClientError, apiFetch, errorMessage } from "@/lib/client-api";
import { functionStarter, STDIO_STARTERS } from "@/lib/templates";
import { isFunctionSig, type ProblemSig } from "@/lib/judge/spec";
import { LANGUAGES } from "@/constants/languages";
import { Difficulty, ProblemMode, type Language } from "@/app/generated/prisma/enums";
import { DIFFICULTY_META } from "@/components/ui/difficulty-badge";
import { Button, ButtonLink, Field, FormError, inputClass, monoInputClass } from "@/components/ui/form";
import { ExamplesEditor, type Example } from "./examples-editor";
import { EMPTY_SPEC, SignatureEditor } from "./signature-editor";
import { StarterEditor, type Templates } from "./starter-editor";

export type ProblemFormValues = {
  id?: string;
  slug?: string;
  contestId: string | null;
  label: string | null;
  order: number;
  title: string;
  difficulty: Difficulty;
  mode: ProblemMode;
  topics: string[];
  tags: string[];
  statement: string;
  inputFormat: string | null;
  outputFormat: string | null;
  constraints: string | null;
  hints: string[];
  editorial: string | null;
  externalUrl: string | null;
  attribution: string | null;
  examples: Example[];
  functionSpec: ProblemSig | null;
  starterTemplates: Templates;
  checker: "LINES" | "TOKENS" | "FLOAT" | "ANY_ORDER" | "ANY_ORDER_NESTED" | "SPECIAL";
  specialJudge?: string | null;
  difficultyEstimated?: boolean;
  timeLimitMs: number;
  memoryLimitKb: number;
  visibility: "PRIVATE" | "PUBLIC";
  isDraft: boolean;
  referenceLanguage: Language | null;
  referenceCode: string | null;
  source?: "CURATED" | "CUSTOM";
};

export type CreateExtras = {
  testCases?: { input: string; expectedOutput: string; isSample: boolean }[];
  originalHtml?: string | null;
};


export const blankProblem = (contestId: string | null = null): ProblemFormValues => ({
  contestId,
  label: null,
  order: 0,
  title: "",
  difficulty: "MEDIUM",
  mode: "STDIN_STDOUT",
  topics: [],
  tags: [],
  statement: "",
  inputFormat: null,
  outputFormat: null,
  constraints: null,
  hints: [],
  editorial: null,
  externalUrl: null,
  attribution: null,
  examples: [],
  functionSpec: null,
  starterTemplates: {},
  checker: "LINES",
  timeLimitMs: 2000,
  memoryLimitKb: 262144,
  visibility: "PRIVATE",
  isDraft: false,
  referenceLanguage: null,
  referenceCode: null,
});

export function Section({ title, description, children, id }: { title: string; description?: ReactNode; children: ReactNode; id?: string }) {
  return (
    <section id={id} className="scroll-mt-20 rounded-xl border border-line bg-surface">
      <header className="border-b border-line px-5 py-3">
        <h2 className="text-sm font-medium">{title}</h2>
        {description && <div className="mt-0.5 text-xs text-ink-muted">{description}</div>}
      </header>
      <div className="space-y-5 p-5">{children}</div>
    </section>
  );
}

/**
 * Create/edit form for a problem. Also used by the HTML importer (with `initial`
 * prefilled from the parsed page, `missing` highlighting what was not detected,
 * and `extras` carrying the tests and original HTML to create with it).
 */
export function ProblemForm({
  initial,
  editing,
  contests,
  topics,
  isAdmin,
  cancelHref,
  missing = [],
  extras,
  onCreated,
  submitLabel,
}: {
  initial: ProblemFormValues;
  editing: boolean;
  contests: { id: string; title: string }[];
  topics: { slug: string; name: string }[];
  isAdmin: boolean;
  cancelHref?: string;
  missing?: string[];
  extras?: CreateExtras;
  onCreated?: (problem: { slug: string; id: string; title: string }) => void;
  submitLabel?: string;
}) {
  const router = useRouter();
  const uid = useId();
  const fid = (name: string) => `${uid}${name}`;
  const [form, setForm] = useState({
    contestId: initial.contestId ?? "",
    label: initial.label ?? "",
    order: String(initial.order ?? 0),
    title: initial.title,
    slug: initial.slug ?? "",
    difficulty: initial.difficulty,
    mode: initial.mode,
    tags: initial.tags.join(", "),
    statement: initial.statement,
    inputFormat: initial.inputFormat ?? "",
    outputFormat: initial.outputFormat ?? "",
    constraints: initial.constraints ?? "",
    hints: initial.hints.join("\n---\n"),
    editorial: initial.editorial ?? "",
    externalUrl: initial.externalUrl ?? "",
    attribution: initial.attribution ?? "",
    checker: initial.checker,
    timeLimitMs: String(initial.timeLimitMs),
    memoryLimitMb: String(Math.round(initial.memoryLimitKb / 1024)),
    visibility: initial.visibility,
    referenceLanguage: initial.referenceLanguage ?? "",
    referenceCode: initial.referenceCode ?? "",
  });
  const [topicSel, setTopicSel] = useState<string[]>(initial.topics);
  const [isDraft, setIsDraft] = useState(initial.isDraft);
  const [confirmRights, setConfirmRights] = useState(false);
  const [curated, setCurated] = useState(initial.source === "CURATED");
  const [examples, setExamples] = useState<Example[]>(initial.examples);
  const [spec, setSpec] = useState<ProblemSig>(initial.functionSpec ?? EMPTY_SPEC);
  const [templates, setTemplates] = useState<Templates>(initial.starterTemplates);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  const dirty = () => setSaved(false);
  const set = (key: keyof typeof form) => (e: { target: { value: string } }) => {
    dirty();
    setForm((f) => ({ ...f, [key]: e.target.value }));
  };
  const isFunction = form.mode === ProblemMode.FUNCTION;
  const miss = (field: string) => missing.includes(field);
  const missHint = (field: string, label = "Not detected in the HTML — please fill in") => (miss(field) ? label : undefined);

  function generateStarter(language: Language) {
    if (!isFunction) return STDIO_STARTERS[language];
    if (isFunctionSig(spec)) {
      if (!spec.name.trim()) return null;
      return functionStarter({ ...spec, params: spec.params.filter((p) => p.name.trim()) }, language);
    }
    return functionStarter(spec, language);
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    setSaved(false);
    setError(null);
    setFieldErrors({});
    const body = {
      contestId: form.contestId || null,
      label: form.label || null,
      order: Number(form.order) || 0,
      title: form.title,
      ...(form.slug.trim() ? { slug: form.slug.trim() } : {}),
      difficulty: form.difficulty,
      mode: form.mode,
      topics: topicSel,
      tags: [...new Set(form.tags.split(",").map((t) => t.trim().toLowerCase()).filter(Boolean))],
      statement: form.statement,
      inputFormat: form.inputFormat || null,
      outputFormat: form.outputFormat || null,
      constraints: form.constraints || null,
      hints: form.hints.split(/\n-{3,}\n/).map((h) => h.trim()).filter(Boolean),
      editorial: form.editorial || null,
      externalUrl: form.externalUrl || null,
      attribution: form.attribution || null,
      checker: form.checker,
      examples: examples.map((ex) => ({ ...ex, explanation: ex.explanation?.trim() || undefined })),
      functionSpec: isFunction ? spec : null,
      starterTemplates: Object.fromEntries(Object.entries(templates).filter(([, code]) => code?.trim())),
      timeLimitMs: Number(form.timeLimitMs),
      memoryLimitKb: Math.round(Number(form.memoryLimitMb) * 1024),
      visibility: form.visibility,
      isDraft,
      confirmRights,
      referenceLanguage: form.referenceCode.trim() ? form.referenceLanguage || null : null,
      referenceCode: form.referenceCode.trim() ? form.referenceCode : null,
      ...(!editing && isAdmin && curated ? { source: "CURATED" } : {}),
      ...(!editing && extras?.testCases ? { testCases: extras.testCases } : {}),
      ...(!editing && extras?.originalHtml ? { originalHtml: extras.originalHtml } : {}),
    };
    try {
      if (editing) {
        const { problem } = await apiFetch<{ problem: { slug: string } }>(`/api/problems/${initial.id}`, { method: "PATCH", body });
        setSaved(true);
        setSaving(false);
        if (problem.slug !== initial.slug) router.replace(`/problems/${problem.slug}/edit`);
        router.refresh();
      } else {
        const { problem } = await apiFetch<{ problem: { slug: string; id: string; title: string } }>("/api/problems", { method: "POST", body });
        if (onCreated) onCreated(problem);
        else {
          router.push(`/problems/${problem.slug}/edit#tests`);
          router.refresh();
        }
      }
    } catch (err) {
      setError(errorMessage(err));
      if (err instanceof ApiClientError) setFieldErrors(err.fieldErrors());
      setSaving(false);
    }
  }

  const missClass = (field: string) => (miss(field) ? "ring-1 ring-warning/70" : "");

  return (
    <form onSubmit={onSubmit} className="space-y-6">
      {missing.length > 0 && (
        <div className="flex gap-2.5 rounded-lg border border-warning/40 bg-warning/5 p-3 text-sm text-ink-2">
          <TriangleAlert className="mt-0.5 size-4 shrink-0 text-warning" aria-hidden />
          <p>
            Some fields were not detected in the uploaded HTML: <strong className="text-ink">{missing.join(", ")}</strong>. They are highlighted
            below — review and fill them in before saving.
          </p>
        </div>
      )}
      <FormError message={error} />

      <Section title="Basics">
        <div className="grid gap-5 sm:grid-cols-6">
          <Field label="Title" htmlFor={fid("title")} error={fieldErrors.title} hint={missHint("title")} className="sm:col-span-4">
            <input id={fid("title")} required maxLength={200} value={form.title} onChange={set("title")} className={`${inputClass} ${missClass("title")}`} aria-invalid={Boolean(fieldErrors.title)} />
          </Field>
          <Field label="URL slug" htmlFor={fid("slug")} error={fieldErrors.slug} hint={editing ? undefined : "Blank = from title"} className="sm:col-span-2">
            <input id={fid("slug")} value={form.slug} onChange={set("slug")} className={inputClass} />
          </Field>
          <Field label="Contest" htmlFor={fid("contestId")} className="sm:col-span-4">
            <select id={fid("contestId")} value={form.contestId} onChange={set("contestId")} className={inputClass}>
              <option value="">No contest (standalone)</option>
              {contests.map((c) => (
                <option key={c.id} value={c.id}>{c.title}</option>
              ))}
            </select>
          </Field>
          <Field label="Label" htmlFor={fid("label")} hint="e.g. A, B1" className="sm:col-span-1">
            <input id={fid("label")} maxLength={10} value={form.label} onChange={set("label")} className={inputClass} />
          </Field>
          <Field label="Order" htmlFor={fid("order")} className="sm:col-span-1">
            <input id={fid("order")} type="number" min={0} max={10000} value={form.order} onChange={set("order")} className={inputClass} />
          </Field>
          <Field label="Difficulty" htmlFor={fid("difficulty")} hint={missHint("difficulty", "Not stated in the HTML; defaulted")} className="sm:col-span-2">
            <select id={fid("difficulty")} value={form.difficulty} onChange={set("difficulty")} className={inputClass}>
              {Object.values(Difficulty).map((d) => (
                <option key={d} value={d}>{DIFFICULTY_META[d].label}</option>
              ))}
            </select>
          </Field>
          <Field label="Time limit (ms)" htmlFor={fid("timeLimitMs")} error={fieldErrors.timeLimitMs} hint={missHint("timeLimit", "Not detected; default 2000 ms")} className="sm:col-span-2">
            <input id={fid("timeLimitMs")} type="number" min={100} max={15000} step={100} required value={form.timeLimitMs} onChange={set("timeLimitMs")} className={`${inputClass} ${missClass("timeLimit")}`} />
          </Field>
          <Field label="Memory limit (MB)" htmlFor={fid("memoryLimitMb")} error={fieldErrors.memoryLimitKb} hint={missHint("memoryLimit", "Not detected; default 256 MB")} className="sm:col-span-2">
            <input id={fid("memoryLimitMb")} type="number" min={16} max={1024} required value={form.memoryLimitMb} onChange={set("memoryLimitMb")} className={`${inputClass} ${missClass("memoryLimit")}`} />
          </Field>
          <Field label="Tags" htmlFor={fid("tags")} hint="Comma-separated, e.g. prefix-sum, greedy" className="sm:col-span-6">
            <input id={fid("tags")} value={form.tags} onChange={set("tags")} className={inputClass} />
          </Field>
          <div className="space-y-1.5 sm:col-span-6">
            <p className="text-xs font-medium text-ink-2">Roadmap topics</p>
            <div className="flex flex-wrap gap-1.5">
              {topics.map((t) => {
                const on = topicSel.includes(t.slug);
                return (
                  <button
                    key={t.slug}
                    type="button"
                    aria-pressed={on}
                    onClick={() => {
                      dirty();
                      setTopicSel((s) => (on ? s.filter((x) => x !== t.slug) : [...s, t.slug]));
                    }}
                    className={`rounded-md border px-2 py-1 text-xs transition-colors ${on ? "border-accent/60 bg-accent/10 text-ink" : "border-line text-ink-muted hover:text-ink"}`}
                  >
                    {t.name}
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      </Section>

      <Section title="Statement" description="Markdown is supported, including tables and $math$.">
        <Field label="Problem statement" htmlFor={fid("statement")} error={fieldErrors.statement} hint={missHint("statement")}>
          <textarea id={fid("statement")} required rows={10} value={form.statement} onChange={set("statement")} className={`${inputClass} ${missClass("statement")}`} aria-invalid={Boolean(fieldErrors.statement)} />
        </Field>
        <div className="grid gap-5 sm:grid-cols-2">
          <Field label="Input format" htmlFor={fid("inputFormat")} hint={missHint("inputFormat")}>
            <textarea id={fid("inputFormat")} rows={4} value={form.inputFormat} onChange={set("inputFormat")} className={`${inputClass} ${missClass("inputFormat")}`} />
          </Field>
          <Field label="Output format" htmlFor={fid("outputFormat")} hint={missHint("outputFormat")}>
            <textarea id={fid("outputFormat")} rows={4} value={form.outputFormat} onChange={set("outputFormat")} className={`${inputClass} ${missClass("outputFormat")}`} />
          </Field>
        </div>
        <Field label="Constraints" htmlFor={fid("constraints")} hint={missHint("constraints")}>
          <textarea id={fid("constraints")} rows={4} value={form.constraints} onChange={set("constraints")} className={`${monoInputClass} ${missClass("constraints")}`} />
        </Field>
        <div className="grid gap-5 sm:grid-cols-2">
          <Field label="External source link" htmlFor={fid("externalUrl")} error={fieldErrors.externalUrl}>
            <input id={fid("externalUrl")} type="url" value={form.externalUrl} onChange={set("externalUrl")} placeholder="https://" className={inputClass} />
          </Field>
          <Field label="Attribution" htmlFor={fid("attribution")} hint="Who wrote the original problem">
            <input id={fid("attribution")} value={form.attribution} onChange={set("attribution")} className={inputClass} />
          </Field>
        </div>
      </Section>

      <Section title="Examples" description={miss("examples") ? <span className="text-warning">No examples were detected in the HTML.</span> : "Shown in the statement. Add them as sample tests in the test manager to make Run use them."}>
        <ExamplesEditor value={examples} onChange={(v) => { dirty(); setExamples(v); }} />
      </Section>

      <Section title="Hints & editorial" description="Separate hints with a line containing ---. Both are hidden behind a click in the workspace.">
        <Field label="Hints" htmlFor={fid("hints")}>
          <textarea id={fid("hints")} rows={4} value={form.hints} onChange={set("hints")} className={inputClass} />
        </Field>
        <Field label="Editorial" htmlFor={fid("editorial")}>
          <textarea id={fid("editorial")} rows={5} value={form.editorial} onChange={set("editorial")} className={inputClass} />
        </Field>
      </Section>

      <Section title="Solution format" description="Function mode: the user writes one method and the judge supplies the I/O driver. Standard I/O: the user writes a full program (typical for contest problems).">
        <div role="radiogroup" aria-label="Problem mode" className="grid gap-2 sm:grid-cols-2">
          {[
            { value: ProblemMode.STDIN_STDOUT, title: "Standard input / output", body: "Full program reads stdin, writes stdout." },
            { value: ProblemMode.FUNCTION, title: "Function (LeetCode style)", body: "Implement a single method of class Solution." },
          ].map((m) => (
            <label key={m.value} className={`cursor-pointer rounded-lg border p-3 transition-colors ${form.mode === m.value ? "border-accent/60 bg-accent/10" : "border-line hover:border-line-strong"}`}>
              <input type="radio" name="mode" value={m.value} checked={form.mode === m.value} onChange={set("mode")} className="sr-only" />
              <span className="block text-sm font-medium">{m.title}</span>
              <span className="mt-0.5 block text-xs text-ink-muted">{m.body}</span>
            </label>
          ))}
        </div>
        {isFunction && <SignatureEditor value={spec} errors={fieldErrors} onChange={(v) => { dirty(); setSpec(v); }} />}
        <Field label="Output checker" htmlFor={fid("checker")} hint="How program output is compared with the expected output.">
          <select id={fid("checker")} value={form.checker} onChange={set("checker")} className={inputClass}>
            <option value="LINES">Exact lines (ignores trailing spaces and blank lines)</option>
            <option value="TOKENS">Tokens (ignores all whitespace layout)</option>
            <option value="FLOAT">Tokens with 1e-6 tolerance for numbers</option>
            <option value="ANY_ORDER">Function answers: list order does not matter</option>
            <option value="ANY_ORDER_NESTED">Function answers: list and inner-list order do not matter</option>
          </select>
        </Field>
      </Section>

      <Section title="Starter code" description="Shown in the editor the first time a language is opened.">
        <StarterEditor value={templates} onChange={(v) => { dirty(); setTemplates(v); }} generate={generateStarter} generateLabel={isFunction ? "Generate from signature" : "Insert default template"} />
      </Section>

      <Section title="Reference solution (optional)" description="A trusted solution you wrote. It runs in the same sandbox as any user code, and can check or generate expected outputs for your tests. Never shown to solvers.">
        <div className="grid gap-5 sm:grid-cols-4">
          <Field label="Language" htmlFor={fid("refLang")} className="sm:col-span-1">
            <select id={fid("refLang")} value={form.referenceLanguage} onChange={set("referenceLanguage")} className={inputClass}>
              <option value="">—</option>
              {LANGUAGES.map((l) => <option key={l.id} value={l.id}>{l.label}</option>)}
            </select>
          </Field>
          <Field label="Code" htmlFor={fid("refCode")} className="sm:col-span-4">
            <textarea id={fid("refCode")} rows={8} spellCheck={false} value={form.referenceCode} onChange={set("referenceCode")} className={`${monoInputClass} [tab-size:4]`} />
          </Field>
        </div>
      </Section>

      <Section title="Visibility">
        <div className="space-y-3 text-sm">
          {isAdmin && !editing && (
            <label className="flex items-center gap-2 text-ink-2">
              <input type="checkbox" checked={curated} onChange={(e) => setCurated(e.target.checked)} className="size-4 accent-[var(--color-accent)]" />
              Platform (curated) problem — public, owned by CodeForge
            </label>
          )}
          {!curated && (
            <>
              <div className="flex gap-4">
                {(["PRIVATE", "PUBLIC"] as const).map((v) => (
                  <label key={v} className="flex items-center gap-2 text-ink-2">
                    <input type="radio" name="visibility" value={v} checked={form.visibility === v} onChange={set("visibility")} className="size-4 accent-[var(--color-accent)]" />
                    {v === "PRIVATE" ? "Private — only you" : "Public — everyone can practice it"}
                  </label>
                ))}
              </div>
              {form.visibility === "PUBLIC" && !isAdmin && (
                <label className="flex items-start gap-2 rounded-md border border-line p-3 text-ink-2">
                  <input type="checkbox" checked={confirmRights} onChange={(e) => setConfirmRights(e.target.checked)} className="mt-0.5 size-4 accent-[var(--color-accent)]" />
                  <span>I have permission to share this problem publicly (I wrote it, or its authors allow redistribution).</span>
                </label>
              )}
            </>
          )}
          <label className="flex items-center gap-2 text-ink-2">
            <input type="checkbox" checked={isDraft} onChange={(e) => { dirty(); setIsDraft(e.target.checked); }} className="size-4 accent-[var(--color-accent)]" />
            Draft — hidden from everyone else even if public
          </label>
        </div>
      </Section>

      <div className="sticky bottom-0 z-10 -mx-4 flex items-center justify-end gap-3 border-t border-line bg-canvas/95 px-4 py-3 backdrop-blur sm:mx-0 sm:rounded-xl sm:border">
        {saved && (
          <span className="mr-auto inline-flex items-center gap-1.5 text-sm text-ink-2">
            <CircleCheck className="size-4 text-good" aria-hidden /> Saved
          </span>
        )}
        {cancelHref && <ButtonLink variant="ghost" href={cancelHref}>Cancel</ButtonLink>}
        <Button type="submit" disabled={saving}>{saving ? "Saving…" : (submitLabel ?? (editing ? "Save problem" : "Create problem"))}</Button>
      </div>
    </form>
  );
}
