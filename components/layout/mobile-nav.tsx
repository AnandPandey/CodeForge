"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Menu, X } from "lucide-react";
import { NAV } from "./nav-links";

export function MobileNav() {
  const [open, setOpen] = useState(false);
  const pathname = usePathname();
  return (
    <div className="md:hidden">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-label={open ? "Close menu" : "Open menu"}
        aria-expanded={open}
        className="grid size-8 place-items-center rounded-md text-ink-2 hover:bg-surface-2"
      >
        {open ? <X className="size-4" aria-hidden /> : <Menu className="size-4" aria-hidden />}
      </button>
      {open && (
        <nav className="absolute inset-x-0 top-14 z-30 border-b border-line bg-canvas p-2" aria-label="Main">
          {NAV.map((n) => (
            <Link
              key={n.href}
              href={n.href}
              onClick={() => setOpen(false)}
              className={`block rounded-md px-3 py-2 text-sm ${pathname.startsWith(n.href) ? "bg-surface-2 text-ink" : "text-ink-2"}`}
            >
              {n.label}
            </Link>
          ))}
        </nav>
      )}
    </div>
  );
}
