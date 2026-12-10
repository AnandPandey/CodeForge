import { Suspense } from "react";
import { ResetForm } from "@/components/auth/auth-form";

export const metadata = { title: "Set a new password" };

export default function ResetPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Set a new password</h1>
      <Suspense><ResetForm /></Suspense>
    </div>
  );
}
