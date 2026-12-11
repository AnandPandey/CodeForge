import * as React from "react";
import { Slot } from "radix-ui";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

export const badgeVariants = cva("inline-flex w-fit shrink-0 items-center justify-center gap-1.5 rounded-md text-xs whitespace-nowrap [&_svg]:pointer-events-none [&_svg]:size-3.5", {
  variants: {
    variant: {
      default: "bg-surface-2 px-1.5 py-0.5 text-ink-2",
      outline: "border border-line px-1.5 py-0.5 text-ink-muted",
      plain: "text-ink",
    },
  },
  defaultVariants: { variant: "default" },
});

export function Badge({ className, variant, asChild = false, ...props }: React.ComponentProps<"span"> & VariantProps<typeof badgeVariants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot.Root : "span";
  return <Comp data-slot="badge" className={cn(badgeVariants({ variant }), className)} {...props} />;
}
