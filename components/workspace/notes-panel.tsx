"use client";

import { useEffect, useRef, useState } from "react";
import { CircleCheck, LoaderCircle } from "lucide-react";

/** Personal notes for a problem; autosaved to the server (or this browser for guests). */
export function NotesPanel({ problemId, initial, signedIn }: { problemId: string; initial: string; signedIn: boolean }) {
  const [text, setText] = useState(initial);
  const [status, setStatus] = useState<"idle" | "saving" | "saved" | "error">("idle");
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const key = `cf-note:${problemId}`;

  useEffect(() => {
    if (signedIn) return;
    try {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setText(localStorage.getItem(key) ?? "");
    } catch {
      /* ignore */
    }
  }, [key, signedIn]);

  function onChange(v: string) {
    setText(v);
    setStatus("saving");
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(async () => {
      try {
        if (signedIn) {
          const res = await fetch(`/api/problems/${problemId}/note`, {
            method: "PUT",
            headers: { "content-type": "application/json" },
            body: JSON.stringify({ content: v }),
          });
          if (!res.ok) throw new Error(String(res.status));
        } else {
          localStorage.setItem(key, v);
        }
        setStatus("saved");
      } catch {
        setStatus("error");
      }
    }, 700);
  }

  return (
    <div className="flex h-full flex-col gap-2 p-4">
      <div className="flex items-center justify-between text-xs text-ink-muted">
        <span>{signedIn ? "Private notes, synced to your account. Markdown welcome." : "Notes are saved in this browser. Log in to sync them."}</span>
        <span className="inline-flex items-center gap-1" aria-live="polite">
          {status === "saving" && <><LoaderCircle className="size-3 animate-spin" aria-hidden />Saving</>}
          {status === "saved" && <><CircleCheck className="size-3 text-good" aria-hidden />Saved</>}
          {status === "error" && <span className="text-warning">Not saved</span>}
        </span>
      </div>
      <textarea
        value={text}
        onChange={(e) => onChange(e.target.value)}
        aria-label="Notes"
        placeholder="Key insight, complexity, edge cases you missed…"
        className="min-h-64 flex-1 resize-none rounded-md border border-line bg-canvas p-3 text-sm leading-relaxed text-ink placeholder:text-ink-muted focus:border-accent focus:outline-none"
      />
    </div>
  );
}
