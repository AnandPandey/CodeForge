import Link from "next/link";
import { CodeXml } from "lucide-react";

export function Logo({ href = "/" }: { href?: string }) {
  return (
    <Link href={href} className="flex items-center gap-2 font-semibold tracking-tight">
      <span className="grid size-7 place-items-center rounded-md bg-accent/15 text-accent">
        <CodeXml className="size-4" aria-hidden />
      </span>
      <span>CodeForge</span>
    </Link>
  );
}
