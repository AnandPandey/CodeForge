"use client";

import Link from "next/link";
import { useRef, useState } from "react";
import { CircleCheck, FileCode2, FileUp, LoaderCircle, Lock, Settings2, TriangleAlert, Upload, X } from "lucide-react";
import { apiFetch, errorMessage } from "@/lib/client-api";
import type { ParsedProblem } from "@/lib/importer/parse-html";
import { Button, Field, FormError, inputClass } from "@/components/ui/form";
import { Markdown } from "@/components/markdown";
import { blankProblem, ProblemForm, type ProblemFormValues } from "@/components/problems/problem-form";

type Draft = {
  fileName: string;
  parsed: ParsedProblem;
  tests: { input: string; expectedOutput: string; isSample?: boolean }[];
  testWarnings: string[];
  originalHtml: string;
  previewHtml: string;
};

type Saved = { slug: string; id: string; title: string };

const RULE_FIELDS = [
  ["title", "Title"],
  ["statement", "Statement"],
  ["inputFormat", "Input format"],
  ["outputFormat", "Output format"],
  ["constraints", "Constraints"],
  ["sampleInput", "Sample inputs"],
  ["sampleOutput", "Sample outputs"],
] as const;

const withNewline = (s: string) => (s.endsWith("\n") ? s : s + "\n");

function toFormValues(d: Draft, contestId: string): ProblemFormValues {
  const p = d.parsed;
  const base = blankProblem(contestId || null);
  const notes = p.notes ? `\n\n## Notes\n\n${p.notes}` : "";
  return {
    ...base,
    title: p.title ?? "",
    label: p.label,
    statement: (p.statement ?? "") + notes,
    inputFormat: p.inputFormat,
    outputFormat: p.outputFormat,
    constraints: p.constraints,
    examples: p.examples,
    difficulty: p.difficulty ?? "MEDIUM",
    tags: p.tags,
    timeLimitMs: p.timeLimitMs ?? 2000,
    memoryLimitKb: p.memoryLimitKb ?? 262144,
    starterTemplates: p.starterCode ? { [p.starterCode.language]: p.starterCode.code } : {},
    attribution: `Imported from ${d.fileName.split("/").pop()}`,
  };
}

function DraftReview({
  draft,
  contestId,
  contests,
  topics,
  isAdmin,
  onSaved,
  saved,
}: {
  draft: Draft;
  contestId: string;
  contests: { id: string; title: string }[];
  topics: { slug: string; name: string }[];
  isAdmin: boolean;
  onSaved: (s: Saved) => void;
  saved: Saved | null;
}) {
  const [view, setView] = useState<"extracted" | "original">("extracted");
  const [useExamples, setUseExamples] = useState(true);
  const p = draft.parsed;
  const missing = [...p.missing, ...(p.difficulty ? [] : ["difficulty"])];
  const tests = [
    ...(useExamples ? p.examples.map((e) => ({ input: withNewline(e.input), expectedOutput: e.output, isSample: true })) : []),
    ...draft.tests.map((t) => ({ input: t.input, expectedOutput: t.expectedOutput, isSample: Boolean(t.isSample) })),
  ];
  const hiddenCount = tests.filter((t) => !t.isSample).length;

  if (saved) {
    return (
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-good/40 bg-good/5 p-4 text-sm">
        <CircleCheck className="size-5 text-good" aria-hidden />
        <span className="text-ink">Saved “{saved.title}”.</span>
        <div className="ml-auto flex gap-2">
          <Link href={`/problems/${saved.slug}/edit#tests`} className="rounded-md border border-line px-3 py-1.5 text-ink-2 hover:text-ink">Manage tests</Link>
          <Link href={`/problems/${saved.slug}`} className="rounded-md bg-accent px-3 py-1.5 text-white hover:bg-accent-strong">Start solving</Link>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {p.warnings.concat(draft.testWarnings).map((w) => (
        <p key={w} className="flex gap-2 rounded-md border border-warning/40 bg-warning/5 px-3 py-2 text-xs text-ink-2">
          <TriangleAlert className="size-3.5 shrink-0 text-warning" aria-hidden /> {w}
        </p>
      ))}

      <div className="rounded-xl border border-line bg-surface">
        <div className="flex flex-wrap items-center gap-1 border-b border-line px-3 py-2">
          {(["extracted", "original"] as const).map((v) => (
            <button key={v} type="button" onClick={() => setView(v)} className={`rounded-md px-3 py-1.5 text-xs ${view === v ? "bg-surface-2 text-ink" : "text-ink-muted hover:text-ink"}`}>
              {v === "extracted" ? "Extracted preview" : "Original page (sanitized)"}
            </button>
          ))}
          <span className="ml-auto text-xs text-ink-muted">{draft.fileName}</span>
        </div>
        <div className="max-h-[28rem] overflow-y-auto p-5">
          {view === "extracted" ? (
            <div className="space-y-4">
              <h3 className="text-lg font-semibold">{p.label && <span className="mr-2 text-ink-muted">{p.label}.</span>}{p.title ?? <span className="text-warning">Untitled — title not detected</span>}</h3>
              <Markdown>{p.statement ?? "_No statement detected._"}</Markdown>
              {p.inputFormat && <><h4 className="text-sm font-semibold">Input</h4><Markdown>{p.inputFormat}</Markdown></>}
              {p.outputFormat && <><h4 className="text-sm font-semibold">Output</h4><Markdown>{p.outputFormat}</Markdown></>}
              {p.constraints && <><h4 className="text-sm font-semibold">Constraints</h4><Markdown>{p.constraints}</Markdown></>}
              {p.examples.map((e, i) => (
                <div key={i} className="grid gap-2 sm:grid-cols-2">
                  <div><p className="mb-1 text-xs text-ink-muted">Example {i + 1} input</p><pre className="rounded-md bg-canvas p-2 font-mono text-xs whitespace-pre-wrap">{e.input}</pre></div>
                  <div><p className="mb-1 text-xs text-ink-muted">Output</p><pre className="rounded-md bg-canvas p-2 font-mono text-xs whitespace-pre-wrap">{e.output}</pre></div>
                </div>
              ))}
            </div>
          ) : (
            // Sanitized on the server, then shown in a sandbox with no scripts and a CSP that blocks external loads.
            <iframe
              title={`Original HTML of ${draft.fileName}`}
              sandbox=""
              className="h-[24rem] w-full rounded-md bg-white"
              srcDoc={`<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:">${draft.previewHtml}`}
            />
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-x-6 gap-y-2 rounded-xl border border-line bg-surface p-4 text-sm">
        <span className="text-ink-2">Tests created with this problem:</span>
        <label className="inline-flex items-center gap-2 text-ink-2">
          <input type="checkbox" checked={useExamples} onChange={(e) => setUseExamples(e.target.checked)} className="size-4 accent-[var(--color-accent)]" />
          {p.examples.length} example(s) as visible sample tests
        </label>
        <span className="inline-flex items-center gap-1.5 text-ink-2"><Lock className="size-3.5" aria-hidden />{hiddenCount} hidden test(s) from the upload</span>
        {hiddenCount === 0 && (
          <p className="w-full text-xs text-warning">
            No hidden judge tests were found. The problem will be saved with sample tests only: you can run and check it against the samples, but
            it cannot be officially accepted until you add hidden tests (manually, JSON, or a ZIP of .in/.out files) on the next screen.
          </p>
        )}
      </div>

      <ProblemForm
        key={contestId}
        editing={false}
        initial={toFormValues(draft, contestId)}
        missing={missing}
        contests={contests}
        topics={topics}
        isAdmin={isAdmin}
        extras={{ testCases: tests, originalHtml: draft.originalHtml }}
        onCreated={onSaved}
        submitLabel="Save problem"
      />
    </div>
  );
}

export function Importer({
  contests: initialContests,
  topics,
  isAdmin,
  defaultContestId,
}: {
  contests: { id: string; title: string }[];
  topics: { slug: string; name: string }[];
  isAdmin: boolean;
  defaultContestId: string;
}) {
  const [contests, setContests] = useState(initialContests);
  const [contestId, setContestId] = useState(defaultContestId);
  const [newContest, setNewContest] = useState({ title: "", university: "", year: "", round: "" });
  const [creatingContest, setCreatingContest] = useState(false);
  const [files, setFiles] = useState<File[]>([]);
  const [rules, setRules] = useState<Record<string, string>>({});
  const [showRules, setShowRules] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fileErrors, setFileErrors] = useState<{ fileName: string; message: string }[]>([]);
  const [drafts, setDrafts] = useState<Draft[]>([]);
  const [active, setActive] = useState(0);
  const [saved, setSaved] = useState<Record<number, Saved>>({});
  const inputRef = useRef<HTMLInputElement>(null);

  function addFiles(list: FileList | null) {
    if (!list) return;
    const ok = [...list].filter((f) => /\.(html?|zip)$/i.test(f.name));
    const rejected = [...list].filter((f) => !/\.(html?|zip)$/i.test(f.name));
    if (rejected.length) setError(`Skipped unsupported file(s): ${rejected.map((f) => f.name).join(", ")}. Use .html, .htm or .zip.`);
    setFiles((fs) => [...fs, ...ok].slice(0, 30));
  }

  async function createContest() {
    setCreatingContest(true);
    setError(null);
    try {
      const { contest } = await apiFetch<{ contest: { id: string; title: string } }>("/api/contests", {
        method: "POST",
        body: {
          title: newContest.title,
          university: newContest.university || null,
          year: newContest.year ? Number(newContest.year) : null,
          round: newContest.round || null,
        },
      });
      setContests((cs) => [contest, ...cs]);
      setContestId(contest.id);
      setNewContest({ title: "", university: "", year: "", round: "" });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setCreatingContest(false);
    }
  }

  async function parse() {
    setBusy(true);
    setError(null);
    setFileErrors([]);
    try {
      const fd = new FormData();
      for (const f of files) fd.append("files", f);
      const activeRules = Object.fromEntries(Object.entries(rules).filter(([, v]) => v.trim()));
      if (Object.keys(activeRules).length) fd.set("rules", JSON.stringify(activeRules));
      const res = await fetch("/api/import/parse", { method: "POST", body: fd });
      const data = await res.json().catch(() => null);
      if (!res.ok) throw new Error(data?.error?.message ?? `Upload failed (${res.status})`);
      setDrafts(data.drafts);
      setFileErrors(data.errors);
      setActive(0);
      setSaved({});
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  if (drafts.length > 0) {
    const savedCount = Object.keys(saved).length;
    return (
      <div className="space-y-5">
        {fileErrors.map((e) => (
          <p key={e.fileName} className="rounded-md border border-critical/40 bg-critical/5 px-3 py-2 text-sm text-ink-2">{e.fileName}: {e.message}</p>
        ))}
        <div className="flex flex-wrap items-center gap-2">
          <p className="text-sm text-ink-2">
            {drafts.length} problem(s) extracted · {savedCount} saved
          </p>
          <Button variant="ghost" className="ml-auto text-xs" onClick={() => { setDrafts([]); setFiles([]); }}>Upload more files</Button>
        </div>
        <div role="tablist" className="flex flex-wrap gap-1">
          {drafts.map((d, i) => (
            <button key={i} role="tab" aria-selected={active === i} onClick={() => setActive(i)} className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs ${active === i ? "border-accent/60 bg-accent/10 text-ink" : "border-line text-ink-muted hover:text-ink"}`}>
              {saved[i] ? <CircleCheck className="size-3.5 text-good" aria-hidden /> : d.parsed.missing.length ? <TriangleAlert className="size-3.5 text-warning" aria-hidden /> : <FileCode2 className="size-3.5" aria-hidden />}
              {d.parsed.label ? `${d.parsed.label}. ` : ""}{d.parsed.title ?? d.fileName}
            </button>
          ))}
        </div>
        <DraftReview
          key={active}
          draft={drafts[active]}
          contestId={contestId}
          contests={contests}
          topics={topics}
          isAdmin={isAdmin}
          saved={saved[active] ?? null}
          onSaved={(s) => {
            setSaved((m) => ({ ...m, [active]: s }));
            const next = drafts.findIndex((_, i) => i !== active && !saved[i]);
            if (next >= 0) setTimeout(() => setActive(next), 1200);
          }}
        />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <FormError message={error} />
      <section className="space-y-4 rounded-xl border border-line bg-surface p-5">
        <h2 className="text-sm font-medium">1. Contest</h2>
        <Field label="Add the imported problems to" htmlFor="contest">
          <select id="contest" value={contestId} onChange={(e) => setContestId(e.target.value)} className={inputClass}>
            <option value="">No contest (standalone problems)</option>
            {contests.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
          </select>
        </Field>
        <details className="rounded-lg border border-line p-3">
          <summary className="cursor-pointer text-sm text-ink-2">Or create a new contest</summary>
          <div className="mt-3 grid gap-3 sm:grid-cols-4">
            <Field label="Contest name" htmlFor="c-title" className="sm:col-span-2"><input id="c-title" value={newContest.title} onChange={(e) => setNewContest({ ...newContest, title: e.target.value })} className={inputClass} /></Field>
            <Field label="University" htmlFor="c-uni"><input id="c-uni" value={newContest.university} onChange={(e) => setNewContest({ ...newContest, university: e.target.value })} className={inputClass} /></Field>
            <Field label="Year" htmlFor="c-year"><input id="c-year" type="number" min={1950} max={2100} value={newContest.year} onChange={(e) => setNewContest({ ...newContest, year: e.target.value })} className={inputClass} /></Field>
            <Field label="Round" htmlFor="c-round" className="sm:col-span-2"><input id="c-round" value={newContest.round} onChange={(e) => setNewContest({ ...newContest, round: e.target.value })} placeholder="e.g. Qualifier" className={inputClass} /></Field>
            <div className="flex items-end sm:col-span-2">
              <Button variant="secondary" disabled={!newContest.title.trim() || creatingContest} onClick={createContest}>
                {creatingContest ? "Creating…" : "Create contest"}
              </Button>
            </div>
          </div>
          <p className="mt-2 text-xs text-ink-muted">New contests are private. You can make them public later if you have permission to share the problems.</p>
        </details>
      </section>

      <section className="space-y-4 rounded-xl border border-line bg-surface p-5">
        <h2 className="text-sm font-medium">2. Files</h2>
        <div
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => { e.preventDefault(); setDragging(false); addFiles(e.dataTransfer.files); }}
          className={`flex flex-col items-center justify-center gap-2 rounded-lg border-2 border-dashed px-6 py-10 text-center transition-colors ${dragging ? "border-accent bg-accent/5" : "border-line"}`}
        >
          <Upload className="size-6 text-ink-muted" aria-hidden />
          <p className="text-sm text-ink-2">Drag and drop .html, .htm or .zip files here</p>
          <Button variant="secondary" onClick={() => inputRef.current?.click()}><FileUp className="size-4" aria-hidden />Choose files</Button>
          <input ref={inputRef} type="file" multiple accept=".html,.htm,.zip,text/html,application/zip" className="sr-only" aria-label="Choose files" onChange={(e) => { addFiles(e.target.files); e.target.value = ""; }} />
          <p className="max-w-lg text-xs text-ink-muted">
            Up to 30 files, 20 MB in total. A ZIP can contain <code className="font-mono">statement.html</code> plus <code className="font-mono">tests/1.in</code>, <code className="font-mono">tests/1.out</code>, … (or one folder per problem). Test files become hidden judge tests.
          </p>
        </div>
        {files.length > 0 && (
          <ul className="divide-y divide-line rounded-lg border border-line">
            {files.map((f, i) => (
              <li key={`${f.name}-${i}`} className="flex items-center gap-3 px-3 py-2 text-sm">
                <FileCode2 className="size-4 text-ink-muted" aria-hidden />
                <span className="min-w-0 flex-1 truncate">{f.name}</span>
                <span className="text-xs text-ink-muted">{(f.size / 1024).toFixed(1)} KB</span>
                <button type="button" onClick={() => setFiles((fs) => fs.filter((_, j) => j !== i))} aria-label={`Remove ${f.name}`} className="text-ink-muted hover:text-ink"><X className="size-4" /></button>
              </li>
            ))}
          </ul>
        )}
        <button type="button" onClick={() => setShowRules((s) => !s)} className="inline-flex items-center gap-1.5 text-xs text-ink-muted hover:text-ink">
          <Settings2 className="size-3.5" aria-hidden /> Custom extraction rules (CSS selectors) for unusual page layouts
        </button>
        {showRules && (
          <div className="grid gap-3 rounded-lg border border-line p-3 sm:grid-cols-2">
            {RULE_FIELDS.map(([key, label]) => (
              <Field key={key} label={label} htmlFor={`rule-${key}`}>
                <input id={`rule-${key}`} value={rules[key] ?? ""} onChange={(e) => setRules({ ...rules, [key]: e.target.value })} placeholder={key === "sampleInput" ? "e.g. .sample-input pre" : "e.g. #problem-title"} className={`${inputClass} font-mono text-xs`} />
              </Field>
            ))}
            <p className="text-xs text-ink-muted sm:col-span-2">Selectors are tried first; fields they don&apos;t find fall back to automatic detection.</p>
          </div>
        )}
      </section>

      <div className="flex justify-end">
        <Button disabled={!files.length || busy} onClick={parse}>
          {busy ? <LoaderCircle className="size-4 animate-spin" aria-hidden /> : <Upload className="size-4" aria-hidden />}
          Extract problems
        </Button>
      </div>
    </div>
  );
}
