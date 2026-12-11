import * as React from "react";
import { cn } from "@/lib/utils";

export const inputStyles =
  "w-full rounded-md border border-line bg-canvas px-3 py-2 text-sm text-ink placeholder:text-ink-muted outline-none " +
  "focus:border-accent focus:ring-1 focus:ring-accent disabled:cursor-not-allowed disabled:opacity-60 aria-[invalid=true]:border-critical";

export function Input({ className, type, ...props }: React.ComponentProps<"input">) {
  return <input type={type} data-slot="input" className={cn(inputStyles, className)} {...props} />;
}

export function Textarea({ className, ...props }: React.ComponentProps<"textarea">) {
  return <textarea data-slot="textarea" className={cn(inputStyles, className)} {...props} />;
}

/** A native <select> styled like the other shadcn inputs (keeps native keyboard/mobile behaviour and form semantics). */
export function NativeSelect({ className, ...props }: React.ComponentProps<"select">) {
  return <select data-slot="select" className={cn(inputStyles, "h-9 py-0", className)} {...props} />;
}
