"use client";

import { useState } from "react";
import { Bookmark } from "lucide-react";
import { apiFetch } from "@/lib/client-api";

export function BookmarkButton({ problemId, initial, size = "sm" }: { problemId: string; initial: boolean; size?: "sm" | "md" }) {
  const [on, setOn] = useState(initial);
  const [busy, setBusy] = useState(false);
  async function toggle() {
    setBusy(true);
    const next = !on;
    setOn(next);
    try {
      await apiFetch(`/api/problems/${problemId}/bookmark`, { method: next ? "PUT" : "DELETE" });
    } catch {
      setOn(!next);
    } finally {
      setBusy(false);
    }
  }
  return (
    <button
      type="button"
      onClick={toggle}
      disabled={busy}
      aria-pressed={on}
      aria-label={on ? "Remove bookmark" : "Bookmark"}
      title={on ? "Remove bookmark" : "Bookmark"}
      className={`grid place-items-center rounded-md transition-colors hover:bg-surface-2 ${size === "md" ? "size-8" : "size-7"} ${on ? "text-accent" : "text-ink-muted hover:text-ink"}`}
    >
      <Bookmark className="size-4" fill={on ? "currentColor" : "none"} aria-hidden />
    </button>
  );
}
