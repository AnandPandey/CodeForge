"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Bookmark, FileUp, GitBranch, History, LogOut, NotebookPen, Settings, Shield, User } from "lucide-react";
import { apiFetch } from "@/lib/client-api";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";

export type MenuUser = { name: string | null; email: string; role: "USER" | "ADMIN" };

/** Account menu (shadcn DropdownMenu on Radix: focus management, arrow keys and Escape for free). */
export function UserMenu({ user }: { user: MenuUser }) {
  const router = useRouter();
  async function logout() {
    await apiFetch("/api/auth/logout", { method: "POST" }).catch(() => {});
    router.push("/");
    router.refresh();
  }
  const initial = (user.name ?? user.email).trim()[0]?.toUpperCase() ?? "?";
  const links: [string, string, typeof User][] = [
    ["/profile", "Profile", User],
    ["/submissions", "Submissions", History],
    ["/bookmarks", "Bookmarks", Bookmark],
    ["/notes", "Notes", NotebookPen],
    ["/settings/github", "GitHub sync", GitBranch],
    ["/import", "Import problems", FileUp],
    ...(user.role === "ADMIN" ? ([["/admin", "Admin", Shield]] as [string, string, typeof User][]) : []),
    ["/profile#settings", "Settings", Settings],
  ];
  return (
    <DropdownMenu>
      <DropdownMenuTrigger aria-label="Account menu" className="grid size-8 place-items-center rounded-full bg-accent/15 text-sm font-medium text-accent outline-none hover:bg-accent/25 focus-visible:ring-2 focus-visible:ring-accent/60">
        {initial}
      </DropdownMenuTrigger>
      <DropdownMenuContent>
        <DropdownMenuLabel>
          <p className="truncate text-sm font-medium text-ink">{user.name ?? "Account"}</p>
          <p className="truncate text-xs font-normal text-ink-muted">{user.email}</p>
        </DropdownMenuLabel>
        <DropdownMenuSeparator />
        {links.map(([href, label, Icon]) => (
          <DropdownMenuItem key={href} asChild>
            <Link href={href}>
              <Icon aria-hidden />
              {label}
            </Link>
          </DropdownMenuItem>
        ))}
        <DropdownMenuSeparator />
        <DropdownMenuItem onSelect={logout}>
          <LogOut aria-hidden />
          Log out
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
