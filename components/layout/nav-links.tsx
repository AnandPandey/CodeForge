"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export const NAV = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/roadmap", label: "Roadmap" },
  { href: "/problems", label: "Problems" },
  { href: "/plans", label: "Lists & Plans" },
  { href: "/contests", label: "Contest Archive" },
];

export function NavLinks({ className = "" }: { className?: string }) {
  const pathname = usePathname();
  return (
    <nav className={`items-center gap-0.5 text-sm ${className}`} aria-label="Main">
      {NAV.map((item) => {
        const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
        return (
          <Link
            key={item.href}
            href={item.href}
            aria-current={active ? "page" : undefined}
            className={`rounded-md px-2.5 py-1.5 whitespace-nowrap transition-colors hover:bg-surface-2 hover:text-ink ${
              active ? "bg-surface-2 text-ink" : "text-ink-2"
            }`}
          >
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}
