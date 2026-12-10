"use client";

import { useState } from "react";
import { Circle, CircleCheck } from "lucide-react";
import { apiFetch } from "@/lib/client-api";

export function PlanCheck({ planSlug, itemId, initial, disabled }: { planSlug: string; itemId: string; initial: boolean; disabled: boolean }) {
  const [done, setDone] = useState(initial);
  async function toggle() {
    const next = !done;
    setDone(next);
    try {
      await apiFetch(`/api/plans/${planSlug}/items/${itemId}/check`, { method: next ? "PUT" : "DELETE" });
    } catch {
      setDone(!next);
    }
  }
  return (
    <button type="button" disabled={disabled} onClick={toggle} aria-pressed={done} aria-label={done ? "Mark as not done" : "Mark as done"} className="disabled:cursor-not-allowed">
      {done ? <CircleCheck className="size-4 text-good" aria-hidden /> : <Circle className="size-4 text-line-strong hover:text-ink-muted" aria-hidden />}
    </button>
  );
}
