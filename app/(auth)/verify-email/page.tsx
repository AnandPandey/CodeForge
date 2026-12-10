import { Suspense } from "react";
import { VerifyEmail } from "@/components/auth/auth-form";

export const metadata = { title: "Verify email" };

export default function VerifyPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Verify your email</h1>
      <Suspense><VerifyEmail /></Suspense>
    </div>
  );
}
