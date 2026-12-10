"use client";

import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { PackageOpen } from "lucide-react";
import { Button } from "@/components/ui/form";

/** Imports a contest package (.codeforge.json) exported from CodeForge. */
export function ContestImportButton() {
  const ref = useRef<HTMLInputElement>(null);
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  async function upload(file: File) {
    setBusy(true);
    const fd = new FormData();
    fd.set("file", file);
    const res = await fetch("/api/contests/import", { method: "POST", body: fd });
    const data = await res.json().catch(() => null);
    setBusy(false);
    if (!res.ok) return window.alert(data?.error?.message ?? "Import failed");
    router.push(`/contests/${data.contest.slug}`);
  }
  return (
    <>
      <Button variant="ghost" disabled={busy} onClick={() => ref.current?.click()} title="Import a contest package exported from CodeForge">
        <PackageOpen className="size-4" aria-hidden />{busy ? "Importing…" : "Import package"}
      </Button>
      <input ref={ref} type="file" accept=".json,application/json" className="sr-only" onChange={(e) => { const f = e.target.files?.[0]; if (f) void upload(f); e.target.value = ""; }} />
    </>
  );
}
