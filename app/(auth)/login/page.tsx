import Link from "next/link";
import { Suspense } from "react";
import { LoginForm } from "@/components/auth/auth-form";

export const metadata = { title: "Log in" };

export default function LoginPage() {
  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <h1 className="text-xl font-semibold">Welcome back</h1>
        <p className="text-sm text-ink-muted">Log in to sync your progress, drafts and notes.</p>
      </div>
      <Suspense><LoginForm /></Suspense>
      <p className="text-center text-sm text-ink-muted">
        New here? <Link href="/signup" className="text-accent hover:underline">Create an account</Link>
      </p>
    </div>
  );
}
