import Link from "next/link";
import { Suspense } from "react";
import { SignupForm } from "@/components/auth/auth-form";

export const metadata = { title: "Sign up" };

export default function SignupPage() {
  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <h1 className="text-xl font-semibold">Create your account</h1>
        <p className="text-sm text-ink-muted">Free. Your submissions, drafts and imported problems stay private to you.</p>
      </div>
      <Suspense><SignupForm /></Suspense>
      <p className="text-center text-sm text-ink-muted">
        Already have an account? <Link href="/login" className="text-accent hover:underline">Log in</Link>
      </p>
    </div>
  );
}
