"use client";

import Link from "next/link";
import { useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { CircleCheck, CloudOff, LoaderCircle, LogIn, Minus, Play, Plus, RotateCcw, Send, TriangleAlert } from "lucide-react";
import { ApiClientError, apiFetch } from "@/lib/client-api";
import { starterFor } from "@/lib/templates";
import type { SubmissionDetail } from "@/lib/judge-types";
import { LANGUAGES } from "@/constants/languages";
import type { Language, ProblemMode } from "@/app/generated/prisma/enums";
import { Button } from "@/components/ui/form";
import { useTheme } from "@/components/layout/theme-toggle";
import { CodeEditor, type EditorMount } from "./code-editor";
import { SubmissionHistory, submissionsKey } from "./submission-history";
import { ServiceError, SubmissionResult } from "./submission-result";
import { TestCasesPanel, type SampleCase } from "./test-cases-panel";
import { NotesPanel } from "./notes-panel";
import { readLocalDrafts, useAutosave, type SaveStatus } from "./use-autosave";
import { ResizeHandle, useResizable } from "./use-resizable";

export type WorkspaceProblem = {
  id: string;
  slug: string;
  mode: ProblemMode;
  functionSpec: unknown;
  starterTemplates: unknown;
  sampleTestCases: SampleCase[];
  hiddenTestCount: number;
  source: "CURATED" | "CUSTOM";
  canEdit: boolean;
};

type LeftTab = "description" | "editorial" | "notes" | "submissions";
type BottomTab = "tests" | "custom" | "result";
type RunState = { kind: "RUN" | "SUBMIT"; custom?: boolean; submissionId?: string; error?: { code: string; message: string } };

const LANG_KEY = "cf:language";
const FONT_KEY = "cf:font-size";
const monacoId = (l: Language) => LANGUAGES.find((x) => x.id === l)!.monaco;
const ALL_LANGS = LANGUAGES.map((l) => l.id);

function SaveIndicator({ status, local }: { status: SaveStatus; local: boolean }) {
  if (status === "idle") return null;
  const map = {
    pending: { icon: null, text: "Unsaved changes" },
    saving: { icon: <LoaderCircle className="size-3.5 animate-spin" aria-hidden />, text: "Saving…" },
    saved: { icon: <CircleCheck className="size-3.5 text-good" aria-hidden />, text: local ? "Saved in this browser" : "Saved" },
    error: { icon: <CloudOff className="size-3.5 text-warning" aria-hidden />, text: "Not saved — will retry" },
  } as const;
  const { icon, text } = map[status];
  return (
    <span className="hidden items-center gap-1.5 text-xs text-ink-muted xl:inline-flex" aria-live="polite">
      {icon}
      {text}
    </span>
  );
}

export function Workspace({
  problem,
  savedCode,
  statement,
  editorial,
  note,
  signedIn,
  preferredLanguage,
}: {
  problem: WorkspaceProblem;
  savedCode: Partial<Record<string, string>>;
  statement: ReactNode;
  editorial: ReactNode | null;
  note: string;
  signedIn: boolean;
  preferredLanguage: Language;
}) {
  const queryClient = useQueryClient();
  const siteTheme = useTheme();
  const [language, setLanguage] = useState<Language>(preferredLanguage);
  const [fontSize, setFontSize] = useState(14);
  const [drafts, setDrafts] = useState<Partial<Record<string, string>>>(savedCode);
  const [draftsReady, setDraftsReady] = useState(signedIn);
  // Code an editor model starts from when first created: a loaded submission,
  // else the saved draft, else the starter. Live edits then live in the Monaco model.
  const [seeded, setSeeded] = useState<Partial<Record<Language, string>>>({});
  const initialCode = (lang: Language) => seeded[lang] ?? drafts[lang] ?? starterFor(problem, lang);
  const codes = useRef<Partial<Record<Language, string>>>({});
  const codeFor = useCallback(
    (lang: Language) => codes.current[lang] ?? drafts[lang] ?? starterFor(problem, lang),
    [problem, drafts],
  );
  const monacoRef = useRef<EditorMount[1] | null>(null);
  const { status: saveStatus, queue, flush } = useAutosave(problem.id, signedIn ? "server" : "local");

  const [leftTab, setLeftTab] = useState<LeftTab>("description");
  const [bottomTab, setBottomTab] = useState<BottomTab>("tests");
  const [customInput, setCustomInput] = useState(problem.sampleTestCases[0]?.input ?? "");
  const [run, setRun] = useState<RunState | null>(null);
  const [busy, setBusy] = useState<"RUN" | "SUBMIT" | null>(null);
  const [mobileView, setMobileView] = useState<"problem" | "code">("problem");

  const { setContainer: setRowEl, size: leftPct, dragging: draggingX, onPointerDown: startDragX } = useResizable({ storageKey: "cf:split-x", initial: 42, min: 25, max: 70, axis: "x" });
  const { setContainer: setColEl, size: editorPct, dragging: draggingY, onPointerDown: startDragY } = useResizable({ storageKey: "cf:split-y", initial: 62, min: 25, max: 85, axis: "y" });

  // Per-browser preferences and guest drafts, restored after mount.
  useEffect(() => {
    try {
      const stored = localStorage.getItem(LANG_KEY) as Language | null;
      // eslint-disable-next-line react-hooks/set-state-in-effect
      if (stored && ALL_LANGS.includes(stored)) setLanguage(stored);
      const f = Number(localStorage.getItem(FONT_KEY));
      if (f >= 10 && f <= 24) setFontSize(f);
    } catch {
      /* storage unavailable */
    }
    if (!signedIn) {
      setDrafts(readLocalDrafts(problem.id, ALL_LANGS));
      setDraftsReady(true);
    }
  }, [problem.id, signedIn]);

  function changeLanguage(lang: Language) {
    setLanguage(lang);
    try {
      localStorage.setItem(LANG_KEY, lang);
    } catch {
      /* storage unavailable */
    }
  }

  function changeFont(delta: number) {
    setFontSize((f) => {
      const next = Math.min(24, Math.max(10, f + delta));
      try {
        localStorage.setItem(FONT_KEY, String(next));
      } catch {
        /* storage unavailable */
      }
      return next;
    });
  }

  const pathFor = (lang: Language) => `${problem.id}/${lang}.${monacoId(lang)}`;

  /** Replace a language's buffer (keeps it undoable when the model exists) and save it. */
  function replaceCode(lang: Language, code: string) {
    codes.current[lang] = code;
    setSeeded((s) => ({ ...s, [lang]: code }));
    const monaco = monacoRef.current;
    const model = monaco?.editor.getModel(monaco.Uri.parse(pathFor(lang)));
    if (model) model.pushEditOperations([], [{ range: model.getFullModelRange(), text: code }], () => null);
    queue(lang, code);
  }

  function onChange(value: string) {
    codes.current[language] = value;
    queue(language, value);
  }

  function resetCode() {
    if (!window.confirm("Replace your code for this language with the starter template?")) return;
    replaceCode(language, starterFor(problem, language));
  }

  function loadSubmission(s: SubmissionDetail) {
    changeLanguage(s.language);
    replaceCode(s.language, s.code);
    setMobileView("code");
  }

  const execute = useCallback(
    async (kind: "RUN" | "SUBMIT", custom = false) => {
      if (busy || !signedIn) return;
      setBusy(kind);
      setBottomTab("result");
      setRun({ kind, custom });
      void flush();
      try {
        const { submission } = await apiFetch<{ submission: { id: string } }>("/api/submissions", {
          method: "POST",
          body: {
            problemId: problem.id,
            language,
            code: codeFor(language),
            kind,
            ...(custom ? { customInput } : {}),
          },
        });
        setRun({ kind, custom, submissionId: submission.id });
        void queryClient.invalidateQueries({ queryKey: submissionsKey(problem.id) });
      } catch (err) {
        setRun({
          kind,
          custom,
          error:
            err instanceof ApiClientError
              ? { code: err.code, message: err.message }
              : { code: "network_error", message: "Could not reach the server. Check your connection." },
        });
      } finally {
        setBusy(null);
      }
    },
    [busy, codeFor, customInput, flush, language, problem.id, queryClient, signedIn],
  );

  // Editor shortcuts call the latest execute() through a ref.
  const executeRef = useRef(execute);
  const bottomRef = useRef(bottomTab);
  useEffect(() => {
    executeRef.current = execute;
    bottomRef.current = bottomTab;
  }, [execute, bottomTab]);

  const onMount = (...[editor, monaco]: EditorMount) => {
    monacoRef.current = monaco;
    editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, () => void executeRef.current("RUN", bottomRef.current === "custom"));
    editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyMod.Shift | monaco.KeyCode.Enter, () => void executeRef.current("SUBMIT"));
    editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS, () => void flush());
  };

  const tabClass = (active: boolean) =>
    `rounded-md px-3 py-1.5 text-xs whitespace-nowrap transition-colors ${active ? "bg-surface-2 text-ink" : "text-ink-muted hover:text-ink"}`;

  const sampleOnly = problem.hiddenTestCount === 0;

  return (
    <div className="flex h-[calc(100dvh-3.5rem)] flex-col">
      <div role="tablist" className="flex gap-1 border-b border-line px-3 py-2 lg:hidden">
        {(["problem", "code"] as const).map((v) => (
          <button key={v} role="tab" aria-selected={mobileView === v} onClick={() => setMobileView(v)} className={tabClass(mobileView === v)}>
            {v === "problem" ? "Problem" : "Code"}
          </button>
        ))}
      </div>

      <div ref={setRowEl} className="flex min-h-0 flex-1" style={{ "--left": `${leftPct}%` } as React.CSSProperties}>
        {/* Left: problem */}
        <div className={`${mobileView === "problem" ? "flex" : "hidden"} min-w-0 flex-1 flex-col lg:flex lg:w-[var(--left)] lg:flex-none`}>
          <div role="tablist" aria-label="Problem panel" className="flex gap-1 overflow-x-auto border-b border-line px-3 py-1.5">
            {(
              [
                ["description", "Description"],
                ...(editorial ? [["editorial", "Editorial & hints"]] : []),
                ["notes", "Notes"],
                ["submissions", "Submissions"],
              ] as [LeftTab, string][]
            ).map(([id, label]) => (
              <button key={id} role="tab" aria-selected={leftTab === id} onClick={() => setLeftTab(id)} className={tabClass(leftTab === id)}>
                {label}
              </button>
            ))}
          </div>
          <div className="min-h-0 flex-1 overflow-y-auto">
            {leftTab === "description" && statement}
            {leftTab === "editorial" && editorial}
            {leftTab === "notes" && <NotesPanel problemId={problem.id} initial={note} signedIn={signedIn} />}
            {leftTab === "submissions" &&
              (signedIn ? (
                <SubmissionHistory problemId={problem.id} onLoadCode={loadSubmission} />
              ) : (
                <p className="p-5 text-sm text-ink-muted">
                  <Link href={`/login?next=/problems/${problem.slug}`} className="text-accent hover:underline">Log in</Link> to see your submission history.
                </p>
              ))}
          </div>
        </div>

        <div className="hidden border-l border-line lg:flex">
          <ResizeHandle axis="x" dragging={draggingX} label="Resize panes" onPointerDown={startDragX} />
        </div>

        {/* Right: editor + console */}
        <div
          ref={setColEl}
          className={`${mobileView === "code" ? "flex" : "hidden"} min-w-0 flex-1 flex-col lg:flex ${draggingX || draggingY ? "select-none" : ""}`}
        >
          <div className="flex flex-wrap items-center gap-2 border-b border-line px-3 py-2">
            <select
              value={language}
              onChange={(e) => changeLanguage(e.target.value as Language)}
              aria-label="Language"
              className="rounded-md border border-line bg-surface px-2 py-1.5 text-sm text-ink focus:border-accent focus:outline-none"
            >
              {LANGUAGES.map((l) => (
                <option key={l.id} value={l.id}>{l.label}</option>
              ))}
            </select>
            <Button variant="ghost" className="px-2 py-1.5 text-xs" onClick={resetCode} title="Reset to starter code">
              <RotateCcw className="size-3.5" aria-hidden />
              <span className="sr-only sm:not-sr-only">Reset</span>
            </Button>
            <div className="flex items-center rounded-md border border-line" aria-label="Font size">
              <button type="button" onClick={() => changeFont(-1)} className="grid size-7 place-items-center text-ink-muted hover:text-ink" aria-label="Smaller font">
                <Minus className="size-3" aria-hidden />
              </button>
              <span className="w-6 text-center text-xs tabular-nums text-ink-2">{fontSize}</span>
              <button type="button" onClick={() => changeFont(1)} className="grid size-7 place-items-center text-ink-muted hover:text-ink" aria-label="Larger font">
                <Plus className="size-3" aria-hidden />
              </button>
            </div>
            <SaveIndicator status={saveStatus} local={!signedIn} />
            <div className="ml-auto flex gap-2">
              {signedIn ? (
                <>
                  <Button
                    variant="secondary"
                    className="py-1.5"
                    disabled={busy !== null}
                    onClick={() => void execute("RUN", bottomTab === "custom")}
                    title={bottomTab === "custom" ? "Run on your custom input (Ctrl+Enter)" : "Run on sample tests (Ctrl+Enter)"}
                  >
                    {busy === "RUN" ? <LoaderCircle className="size-4 animate-spin" aria-hidden /> : <Play className="size-4" aria-hidden />}
                    Run
                  </Button>
                  <Button className="py-1.5" disabled={busy !== null} onClick={() => void execute("SUBMIT")} title="Submit against all tests (Ctrl+Shift+Enter)">
                    {busy === "SUBMIT" ? <LoaderCircle className="size-4 animate-spin" aria-hidden /> : <Send className="size-4" aria-hidden />}
                    Submit
                  </Button>
                </>
              ) : (
                <Link
                  href={`/login?next=/problems/${problem.slug}`}
                  className="inline-flex items-center gap-1.5 rounded-md bg-accent px-3 py-1.5 text-sm font-medium text-white hover:bg-accent-strong"
                >
                  <LogIn className="size-4" aria-hidden /> Log in to run code
                </Link>
              )}
            </div>
          </div>

          <div className="min-h-0" style={{ height: `${editorPct}%` }}>
            {draftsReady && (
              <CodeEditor
                path={pathFor(language)}
                language={monacoId(language)}
                defaultValue={initialCode(language)}
                onChange={onChange}
                onMount={onMount}
                theme={siteTheme}
                fontSize={fontSize}
              />
            )}
          </div>

          <div className="border-t border-line">
            <ResizeHandle axis="y" dragging={draggingY} label="Resize editor and results" onPointerDown={startDragY} />
          </div>

          <div className="flex min-h-0 flex-1 flex-col bg-surface">
            <div role="tablist" className="flex items-center gap-1 border-b border-line px-3 py-1.5">
              {(
                [
                  ["tests", "Test cases"],
                  ["custom", "Custom input"],
                  ["result", "Result"],
                ] as const
              ).map(([id, label]) => (
                <button key={id} role="tab" aria-selected={bottomTab === id} onClick={() => setBottomTab(id)} className={tabClass(bottomTab === id)}>
                  {label}
                </button>
              ))}
              {sampleOnly && (
                <span className="ml-auto hidden items-center gap-1 text-[11px] text-warning sm:inline-flex" title="Submit runs only the sample tests; results are not official">
                  <TriangleAlert className="size-3" aria-hidden /> Sample tests only
                </span>
              )}
            </div>
            <div className="min-h-0 flex-1 overflow-y-auto">
              {bottomTab === "tests" && <TestCasesPanel samples={problem.sampleTestCases} hiddenCount={problem.hiddenTestCount} />}
              {bottomTab === "custom" && (
                <div className="space-y-2 p-4">
                  <label htmlFor="custom-input" className="block text-xs text-ink-muted">
                    {problem.mode === "FUNCTION"
                      ? "One argument per line, in JSON notation (e.g. [1,2,3] then 5). Press Run to execute."
                      : "Standard input for your program. Press Run to execute."}
                  </label>
                  <textarea
                    id="custom-input"
                    value={customInput}
                    onChange={(e) => setCustomInput(e.target.value)}
                    spellCheck={false}
                    rows={6}
                    className="w-full resize-y rounded-md border border-line bg-canvas p-2.5 font-mono text-xs text-ink focus:border-accent focus:outline-none"
                  />
                </div>
              )}
              {bottomTab === "result" &&
                (run?.error ? (
                  <ServiceError {...run.error} />
                ) : run?.submissionId ? (
                  <SubmissionResult id={run.submissionId} sampleOnly={sampleOnly} />
                ) : run ? (
                  <p className="flex items-center gap-2 p-4 text-sm text-ink-muted">
                    <LoaderCircle className="size-4 animate-spin" aria-hidden />
                    {run.kind === "RUN" ? (run.custom ? "Running on your input…" : "Running on sample tests…") : "Judging against all tests…"}
                  </p>
                ) : (
                  <p className="p-4 text-sm text-ink-muted">
                    Run your code on the samples (Ctrl+Enter) or submit it (Ctrl+Shift+Enter) to see results here.
                  </p>
                ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
