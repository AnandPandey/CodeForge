"use client";

import { useState } from "react";
import { CircleCheck } from "lucide-react";
import { apiFetch, errorMessage } from "@/lib/client-api";
import { Button } from "@/components/ui/form";

/** For problems CodeForge cannot judge: record that you solved it on the original site. */
export function SelfReportButton({ problemId, initial }: { problemId: string; initial: boolean }) {
  const [solved, setSolved] = useState(initial);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function toggle() {
    setBusy(true);
    setError(null);
    try {
      await apiFetch(`/api/problems/${problemId}/self-report`, { method: solved ? "DELETE" : "PUT" });
      setSolved(!solved);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="space-y-1">
      <Button variant={solved ? "secondary" : "primary"} disabled={busy} onClick={toggle} aria-pressed={solved}>
        <CircleCheck className="size-4" aria-hidden />
        {solved ? "Marked as solved (unmark)" : "I solved this elsewhere"}
      </Button>
      {error && <p className="text-xs text-critical">{error}</p>}
    </div>
  );
}
