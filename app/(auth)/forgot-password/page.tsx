import Link from "next/link";
import { ForgotForm } from "@/components/auth/auth-form";

export const metadata = { title: "Reset password" };

export default function ForgotPage() {
  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <h1 className="text-xl font-semibold">Reset your password</h1>
        <p className="text-sm text-ink-muted">We&apos;ll send a link to set a new password.</p>
      </div>
      <ForgotForm />
      <p className="text-center text-sm text-ink-muted"><Link href="/login" className="text-accent hover:underline">Back to log in</Link></p>
    </div>
  );
}
