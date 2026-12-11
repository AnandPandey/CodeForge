"use client";

import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { ArrowDown, ArrowUp, Eye, EyeOff, FileUp, FlaskConical, ListPlus, Lock, Pencil, Plus, Trash2 } from "lucide-react";
import { apiFetch, ApiClientError, errorMessage } from "@/lib/client-api";
import type { OwnerTestCase } from "@/lib/problems";
import { Button, FormError, monoInputClass } from "@/components/ui/form";
import { StatusBadge } from "@/components/ui/status-badge";
import type { SubmissionStatus } from "@/app/generated/prisma/enums";
import { useConfirm } from "@/components/confirm";

const formatBytes = (n: number) => (n < 1024 ? `${n} B` : `${(n / 1024).toFixed(1)} KB`);
const pre = "max-h-40 overflow-auto rounded-md bg-canvas p-2 font-mono text-xs whitespace-pre-wrap text-ink-2";

type ValidationRow = { testCaseId: string; status: SubmissionStatus; matches: boolean; referenceOutput: string | null; stderr: string };

function CaseEditor({
  initial,
  submitLabel,
  showVisibility,
  busy,
  onSubmit,
  onCancel,
}: {
  initial?: { input: string; expectedOutput: string };
  submitLabel: string;
  showVisibility: boolean;
  busy: boolean;
  onSubmit: (v: { input: string; expectedOutput: string; isSample: boolean }) => void;
  onCancel?: () => void;
}) {
  const [input, setInput] = useState(initial?.input ?? "");
  const [expectedOutput, setExpectedOutput] = useState(initial?.expectedOutput ?? "");
  const [isSample, setIsSample] = useState(false);
  const loadFile = (setter: (v: string) => void) => async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) setter(await file.text());
    e.target.value = "";
  };
  const area = (label: string, value: string, setter: (v: string) => void) => (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-ink-2">{label}</span>
        <label className="inline-flex cursor-pointer items-center gap-1 text-xs text-ink-muted hover:text-ink">
          <FileUp className="size-3.5" aria-hidden /> Load file
          <input type="file" className="sr-only" onChange={loadFile(setter)} />
        </label>
      </div>
      <textarea rows={5} spellCheck={false} value={value} onChange={(e) => setter(e.target.value)} aria-label={label} className={monoInputClass} />
    </div>
  );
  return (
    <div className="space-y-3">
      <div className="grid gap-3 sm:grid-cols-2">
        {area("Input", input, setInput)}
        {area("Expected output", expectedOutput, setExpectedOutput)}
      </div>
      <div className="flex flex-wrap items-center justify-between gap-3">
        {showVisibility ? (
          <label className="inline-flex items-center gap-2 text-sm text-ink-2">
            <input type="checkbox" checked={isSample} onChange={(e) => setIsSample(e.target.checked)} className="size-4 accent-[var(--color-accent)]" />
            Sample (visible to solvers; used by Run)
          </label>
        ) : (
          <span />
        )}
        <div className="flex gap-2">
          {onCancel && <Button variant="ghost" onClick={onCancel}>Cancel</Button>}
          <Button disabled={busy || !input.trim()} onClick={() => onSubmit({ input, expectedOutput, isSample })}>
            {busy ? "Saving…" : submitLabel}
          </Button>
        </div>
      </div>
    </div>
  );
}

export function TestCaseManager({
  problemId,
  initial,
  examples,
  hasReference,
}: {
  problemId: string;
  initial: OwnerTestCase[];
  examples: { input: string; output: string }[];
  hasReference: boolean;
}) {
  const router = useRouter();
  const confirm = useConfirm();
  const [cases, setCases] = useState(initial);
  const [editing, setEditing] = useState<string | null>(null);
  const [adding, setAdding] = useState(false);
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [validation, setValidation] = useState<Map<string, ValidationRow> | null>(null);
  const importRef = useRef<HTMLInputElement>(null);
  const [importAsSample, setImportAsSample] = useState(false);

  const base = `/api/problems/${problemId}/testcases`;
  const samples = cases.filter((c) => c.isSample);
  const hidden = cases.filter((c) => !c.isSample);

  async function run(key: string, fn: () => Promise<void>) {
    setBusy(key);
    setError(null);
    setNotice(null);
    try {
      await fn();
      router.refresh();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(null);
    }
  }

  const replaceCase = (tc: OwnerTestCase) => setCases((cs) => cs.map((c) => (c.id === tc.id ? tc : c)));

  const add = (v: { input: string; expectedOutput: string; isSample: boolean }) =>
    run("add", async () => {
      const { testCases } = await apiFetch<{ testCases: OwnerTestCase[] }>(base, { method: "POST", body: { testCases: [v] } });
      setCases((cs) => [...cs, ...testCases]);
      setAdding(false);
    });

  const addExamples = () =>
    run("examples", async () => {
      const existing = new Set(samples.map((s) => `${s.input?.trim()}\u0000${s.expectedOutput?.trim()}`));
      const fresh = examples.filter((e) => !existing.has(`${e.input.trim()}\u0000${e.output.trim()}`));
      if (!fresh.length) {
        setNotice("All examples are already sample tests.");
        return;
      }
      const { testCases } = await apiFetch<{ testCases: OwnerTestCase[] }>(base, {
        method: "POST",
        body: { testCases: fresh.map((e) => ({ input: e.input.endsWith("\n") ? e.input : e.input + "\n", expectedOutput: e.output, isSample: true })) },
      });
      setCases((cs) => [...cs, ...testCases]);
      setNotice(`Added ${testCases.length} sample test(s) from the examples.`);
    });

  const update = (id: string, body: object) =>
    run(id, async () => {
      const { testCase } = await apiFetch<{ testCase: OwnerTestCase }>(`${base}/${id}`, { method: "PATCH", body });
      replaceCase(testCase);
      setEditing(null);
    });

  const remove = async (id: string) => {
    if (!(await confirm({ title: "Delete this test case?", confirmLabel: "Delete", destructive: true }))) return;
    await run(id, async () => {
      await apiFetch(`${base}/${id}`, { method: "DELETE" });
      setCases((cs) => cs.filter((c) => c.id !== id));
    });
  };

  const move = (id: string, dir: -1 | 1) =>
    run(id, async () => {
      const group = cases.filter((c) => c.isSample === cases.find((x) => x.id === id)!.isSample);
      const i = group.findIndex((c) => c.id === id);
      const j = i + dir;
      if (j < 0 || j >= group.length) return;
      [group[i], group[j]] = [group[j], group[i]];
      const other = cases.filter((c) => c.isSample !== group[0].isSample);
      const ordered = group[0].isSample ? [...group, ...other] : [...other, ...group];
      await apiFetch(`${base}/reorder`, { method: "POST", body: { order: ordered.map((c) => c.id) } });
      setCases(ordered.map((c, order) => ({ ...c, order })));
    });

  async function importFile(file: File) {
    await run("import", async () => {
      const fd = new FormData();
      fd.set("file", file);
      fd.set("isSample", String(importAsSample));
      const res = await fetch(`${base}/import`, { method: "POST", body: fd });
      const data = await res.json().catch(() => null);
      if (!res.ok) throw new ApiClientError(res.status, data?.error?.code ?? "error", data?.error?.message ?? "Import failed");
      setCases((cs) => [...cs, ...(data.testCases as OwnerTestCase[])]);
      setNotice(`Imported ${data.testCases.length} test(s).${data.warnings?.length ? " " + data.warnings.join(" ") : ""}`);
    });
  }

  const validate = (apply: boolean) =>
    run("validate", async () => {
      const res = await apiFetch<{ compileError: string | null; tests: ValidationRow[]; updated: number }>(`/api/problems/${problemId}/validate-reference`, {
        method: "POST",
        body: { apply },
      });
      if (res.compileError) {
        setError(`Reference solution failed to compile:\n${res.compileError}`);
        return;
      }
      setValidation(new Map(res.tests.map((t) => [t.testCaseId, t])));
      const bad = res.tests.filter((t) => !t.matches).length;
      setNotice(
        apply
          ? `Updated ${res.updated} expected output(s) from the reference solution.`
          : bad
            ? `${bad} of ${res.tests.length} test(s) disagree with the reference solution.`
            : `All ${res.tests.length} tests agree with the reference solution.`,
      );
      if (apply) {
        const { testCases } = await apiFetch<{ testCases: OwnerTestCase[] }>(base);
        setCases(testCases);
      }
    });

  const iconButton = "rounded p-1.5 text-ink-muted hover:bg-surface-2 hover:text-ink disabled:opacity-40";

  function Row({ tc, index, total }: { tc: OwnerTestCase; index: number; total: number }) {
    const v = validation?.get(tc.id);
    if (editing === tc.id) {
      return (
        <div className="rounded-lg border border-accent/40 p-3">
          <CaseEditor
            initial={{ input: tc.input ?? "", expectedOutput: tc.expectedOutput ?? "" }}
            submitLabel="Save"
            showVisibility={false}
            busy={busy === tc.id}
            onSubmit={({ input, expectedOutput }) => update(tc.id, { input, expectedOutput })}
            onCancel={() => setEditing(null)}
          />
        </div>
      );
    }
    return (
      <div className="rounded-lg border border-line p-3">
        <div className="mb-2 flex flex-wrap items-center gap-2">
          <span className="text-xs text-ink-muted">
            {tc.isSample ? "Sample" : "Hidden"} {index + 1} · in {formatBytes(tc.inputBytes)} · out {formatBytes(tc.outputBytes)}
          </span>
          {v && (
            <span className="text-xs">
              {v.matches ? <StatusBadge status="ACCEPTED" /> : <StatusBadge status={v.status} />}
              <span className="sr-only"> (reference check)</span>
            </span>
          )}
          <div className="ml-auto flex">
            <button type="button" className={iconButton} disabled={index === 0 || busy !== null} onClick={() => move(tc.id, -1)} aria-label="Move up"><ArrowUp className="size-4" /></button>
            <button type="button" className={iconButton} disabled={index === total - 1 || busy !== null} onClick={() => move(tc.id, 1)} aria-label="Move down"><ArrowDown className="size-4" /></button>
            {tc.input !== null && <button type="button" className={iconButton} onClick={() => setEditing(tc.id)} aria-label="Edit test"><Pencil className="size-4" /></button>}
            <button
              type="button"
              className={iconButton}
              disabled={busy === tc.id}
              onClick={async () => {
                if (tc.isSample || (await confirm({ title: "Make this test a visible sample?", description: "Its contents will be shown to solvers.", confirmLabel: "Make sample" }))) update(tc.id, { isSample: !tc.isSample });
              }}
              aria-label={tc.isSample ? "Make hidden" : "Make sample"}
              title={tc.isSample ? "Make hidden" : "Make sample"}
            >
              {tc.isSample ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
            </button>
            <button type="button" className={iconButton} disabled={busy === tc.id} onClick={() => remove(tc.id)} aria-label="Delete test"><Trash2 className="size-4" /></button>
          </div>
        </div>
        {tc.input === null ? (
          <p className="text-xs text-ink-muted">Large test — contents not shown inline. You can still reorder, hide/show or delete it.</p>
        ) : (
          <div className="grid gap-2 sm:grid-cols-2">
            <pre className={pre}>{tc.input || <span className="text-ink-muted">(empty)</span>}</pre>
            <pre className={pre}>{tc.expectedOutput || <span className="text-ink-muted">(empty)</span>}</pre>
          </div>
        )}
        {v && !v.matches && v.referenceOutput !== null && (
          <div className="mt-2">
            <p className="mb-1 text-xs text-warning">Reference solution printed:</p>
            <pre className={pre}>{v.referenceOutput}</pre>
          </div>
        )}
        {v && v.stderr && !v.matches && <pre className={`${pre} mt-2`}>{v.stderr}</pre>}
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <FormError message={error} />
      {notice && <p className="rounded-md border border-line bg-surface-2 px-3 py-2 text-sm text-ink-2">{notice}</p>}

      {hidden.length === 0 && (
        <p className="rounded-md border border-warning/40 bg-warning/5 px-3 py-2 text-sm text-ink-2">
          This problem has no hidden tests, so submissions can only be checked against samples and are never officially accepted.
          Add hidden tests below (manually, or import JSON / a ZIP of <code className="font-mono">1.in</code>/<code className="font-mono">1.out</code> files).
        </p>
      )}

      <div className="flex flex-wrap items-center gap-2">
        <Button variant="secondary" onClick={() => setAdding(true)}><Plus className="size-4" aria-hidden />Add test</Button>
        {examples.length > 0 && (
          <Button variant="secondary" onClick={addExamples} disabled={busy !== null}><ListPlus className="size-4" aria-hidden />Add examples as samples</Button>
        )}
        <Button variant="secondary" onClick={() => importRef.current?.click()} disabled={busy !== null}>
          <FileUp className="size-4" aria-hidden />{busy === "import" ? "Importing…" : "Import JSON / ZIP"}
        </Button>
        <input
          ref={importRef}
          type="file"
          accept=".json,.zip,application/json,application/zip"
          className="sr-only"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) void importFile(f);
            e.target.value = "";
          }}
        />
        <label className="inline-flex items-center gap-1.5 text-xs text-ink-muted">
          <input type="checkbox" checked={importAsSample} onChange={(e) => setImportAsSample(e.target.checked)} className="accent-[var(--color-accent)]" />
          import as samples
        </label>
        {hasReference && cases.length > 0 && (
          <div className="ml-auto flex gap-2">
            <Button variant="ghost" onClick={() => validate(false)} disabled={busy !== null}>
              <FlaskConical className="size-4" aria-hidden />{busy === "validate" ? "Running reference…" : "Check with reference"}
            </Button>
            {validation && [...validation.values()].some((v) => !v.matches && v.status === "WRONG_ANSWER") && (
              <Button variant="ghost" onClick={async () => (await confirm({ title: "Use the reference solution's outputs?", description: "Mismatching expected outputs are overwritten.", confirmLabel: "Overwrite", destructive: true })) && validate(true)} disabled={busy !== null}>
                Use reference outputs
              </Button>
            )}
          </div>
        )}
      </div>

      {adding && (
        <div className="rounded-lg border border-line bg-canvas/40 p-3">
          <p className="mb-2 text-xs font-medium text-ink-2">New test case</p>
          <CaseEditor submitLabel="Add test case" showVisibility busy={busy === "add"} onSubmit={add} onCancel={() => setAdding(false)} />
        </div>
      )}

      <div className="space-y-2">
        <h3 className="flex items-center gap-2 text-xs font-medium tracking-wide text-ink-2 uppercase"><Eye className="size-3.5" aria-hidden /> Samples · {samples.length}</h3>
        {samples.length === 0 && <p className="text-xs text-ink-muted">No sample tests. Samples are visible to solvers and are what Run executes.</p>}
        {samples.map((tc, i) => <Row key={tc.id} tc={tc} index={i} total={samples.length} />)}
      </div>

      <div className="space-y-2">
        <h3 className="flex items-center gap-2 text-xs font-medium tracking-wide text-ink-2 uppercase"><Lock className="size-3.5" aria-hidden /> Hidden · {hidden.length}</h3>
        <p className="text-xs text-ink-muted">Hidden tests are only visible to you (the author). Solvers only ever see “n of m tests passed”.</p>
        {hidden.map((tc, i) => <Row key={tc.id} tc={tc} index={i} total={hidden.length} />)}
      </div>
    </div>
  );
}
