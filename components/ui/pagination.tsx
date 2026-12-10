import Link from "next/link";
import { ChevronLeft, ChevronRight } from "lucide-react";

export function Pagination({ page, pageCount, href }: { page: number; pageCount: number; href: (page: number) => string }) {
  if (pageCount <= 1) return null;
  const btn = "inline-flex h-8 items-center gap-1 rounded-md border border-line px-2.5 text-xs text-ink-2 hover:text-ink";
  return (
    <nav className="flex items-center justify-between gap-3 px-4 py-3 text-xs text-ink-muted" aria-label="Pagination">
      {page > 1 ? <Link className={btn} href={href(page - 1)}><ChevronLeft className="size-3.5" aria-hidden />Previous</Link> : <span />}
      <span>Page {page} of {pageCount}</span>
      {page < pageCount ? <Link className={btn} href={href(page + 1)}>Next<ChevronRight className="size-3.5" aria-hidden /></Link> : <span />}
    </nav>
  );
}
