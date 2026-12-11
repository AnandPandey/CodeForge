import Link from "next/link";
import type { ComponentProps, ReactNode } from "react";
import { Button as ShadcnButton } from "@/components/ui/button";
import { inputStyles } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { cn } from "@/lib/utils";

/**
 * Thin compatibility layer over the shadcn/ui primitives in this folder, so existing
 * forms keep their API (variant names "primary" | "secondary" | "danger" | "ghost").
 */
export const inputClass = inputStyles;
export const monoInputClass = `${inputStyles} font-mono text-[13px] leading-relaxed`;

export function Field({ label, htmlFor, hint, error, children, className = "" }: { label: string; htmlFor?: string; hint?: ReactNode; error?: string; children: ReactNode; className?: string }) {
  return (
    <div className={cn("space-y-1.5", className)}>
      <Label htmlFor={htmlFor}>{label}</Label>
      {children}
      {error ? <p className="text-xs text-critical">{error}</p> : hint && <p className="text-xs text-ink-muted">{hint}</p>}
    </div>
  );
}

type Variant = "primary" | "secondary" | "danger" | "ghost";
const MAP = { primary: "default", secondary: "secondary", danger: "destructive", ghost: "ghost" } as const;

export function Button({ variant = "primary", ...props }: Omit<ComponentProps<typeof ShadcnButton>, "variant"> & { variant?: Variant }) {
  return <ShadcnButton variant={MAP[variant]} {...props} />;
}

export function ButtonLink({ variant = "primary", className, ...props }: ComponentProps<typeof Link> & { variant?: Variant }) {
  return (
    <ShadcnButton asChild variant={MAP[variant]} className={className}>
      <Link {...props} />
    </ShadcnButton>
  );
}

export function FormError({ message }: { message: string | null }) {
  if (!message) return null;
  return (
    <p role="alert" className="rounded-md border border-critical/40 bg-critical/10 px-3 py-2 text-sm whitespace-pre-wrap text-ink">
      {message}
    </p>
  );
}
