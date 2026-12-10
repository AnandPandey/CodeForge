"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Bookmark, FileUp, History, LogOut, NotebookPen, Settings, Shield, User } from "lucide-react";
import { apiFetch } from "@/lib/client-api";

export type MenuUser = { name: string | null; email: string; role: "USER" | "ADMIN" };

export function UserMenu({ user }: { user: MenuUser }) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const router = useRouter();

  useEffect(() => {
    if (!open) return;
    const close = (e: MouseEvent) => !ref.current?.contains(e.target as Node) && setOpen(false);
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    document.addEventListener("mousedown", close);
    document.addEventListener("keydown", esc);
    return () => {
      document.removeEventListener("mousedown", close);
      document.removeEventListener("keydown", esc);
    };
  }, [open]);

  async function logout() {
    await apiFetch("/api/auth/logout", { method: "POST" }).catch(() => {});
    router.push("/");
    router.refresh();
  }

  const item = "flex w-full items-center gap-2 rounded-md px-2.5 py-1.5 text-sm text-ink-2 hover:bg-surface-2 hover:text-ink";
  const initial = (user.name ?? user.email).trim()[0]?.toUpperCase() ?? "?";
  return (
    <div className="relative" ref={ref}>
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label="Account menu"
        className="grid size-8 place-items-center rounded-full bg-accent/15 text-sm font-medium text-accent hover:bg-accent/25"
      >
        {initial}
      </button>
      {open && (
        <div role="menu" className="absolute right-0 z-30 mt-2 w-56 rounded-lg border border-line bg-surface p-1 shadow-xl">
          <div className="border-b border-line px-2.5 py-2">
            <p className="truncate text-sm font-medium text-ink">{user.name ?? "Account"}</p>
            <p className="truncate text-xs text-ink-muted">{user.email}</p>
          </div>
          <div className="py-1" onClick={() => setOpen(false)}>
            <Link role="menuitem" href="/profile" className={item}><User className="size-4" aria-hidden />Profile</Link>
            <Link role="menuitem" href="/submissions" className={item}><History className="size-4" aria-hidden />Submissions</Link>
            <Link role="menuitem" href="/bookmarks" className={item}><Bookmark className="size-4" aria-hidden />Bookmarks</Link>
            <Link role="menuitem" href="/notes" className={item}><NotebookPen className="size-4" aria-hidden />Notes</Link>
            <Link role="menuitem" href="/import" className={item}><FileUp className="size-4" aria-hidden />Import problems</Link>
            {user.role === "ADMIN" && (
              <Link role="menuitem" href="/admin" className={item}><Shield className="size-4" aria-hidden />Admin</Link>
            )}
            <Link role="menuitem" href="/profile#settings" className={item}><Settings className="size-4" aria-hidden />Settings</Link>
          </div>
          <div className="border-t border-line pt-1">
            <button role="menuitem" type="button" onClick={logout} className={item}>
              <LogOut className="size-4" aria-hidden />Log out
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
