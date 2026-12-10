"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { LoaderCircle } from "lucide-react";
import { ApiClientError, apiFetch, errorMessage } from "@/lib/client-api";
import { Button, Field, FormError, inputClass } from "@/components/ui/form";

/** Only allow same-site relative redirects after login. */
export function safeNext(next: string | null) {
  return next && next.startsWith("/") && !next.startsWith("//") ? next : "/dashboard";
}

export function LoginForm() {
  const router = useRouter();
  const params = useSearchParams();
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    setBusy(true);
    setError(null);
    try {
      await apiFetch("/api/auth/login", { method: "POST", body: { email: form.get("email"), password: form.get("password") } });
      router.push(safeNext(params.get("next")));
      router.refresh();
    } catch (err) {
      setError(errorMessage(err));
      setBusy(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-4" noValidate>
      <FormError message={error} />
      <Field label="Email" htmlFor="email">
        <input id="email" name="email" type="email" autoComplete="email" required className={inputClass} />
      </Field>
      <Field label="Password" htmlFor="password">
        <input id="password" name="password" type="password" autoComplete="current-password" required className={inputClass} />
      </Field>
      <div className="flex items-center justify-between text-xs">
        <Link href="/forgot-password" className="text-ink-muted hover:text-ink">Forgot password?</Link>
      </div>
      <Button type="submit" className="w-full" disabled={busy}>
        {busy && <LoaderCircle className="size-4 animate-spin" aria-hidden />}
        Log in
      </Button>
    </form>
  );
}

export function SignupForm() {
  const router = useRouter();
  const params = useSearchParams();
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<{ text: string; link?: string } | null>(null);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    setBusy(true);
    setError(null);
    setFieldErrors({});
    try {
      const res = await apiFetch<{ needsVerification: boolean; devVerifyLink?: string }>("/api/auth/signup", {
        method: "POST",
        body: { name: form.get("name"), email: form.get("email"), password: form.get("password") },
      });
      if (res.needsVerification) {
        setNotice({ text: "Check your inbox for a confirmation link to finish creating your account." });
        setBusy(false);
        return;
      }
      if (res.devVerifyLink) {
        try {
          sessionStorage.setItem("cf-dev-verify", res.devVerifyLink);
        } catch {
          /* ignore */
        }
      }
      router.push(safeNext(params.get("next")));
      router.refresh();
    } catch (err) {
      if (err instanceof ApiClientError) setFieldErrors(err.fieldErrors());
      setError(errorMessage(err));
      setBusy(false);
    }
  }

  if (notice) return <p className="rounded-md border border-line bg-surface p-4 text-sm text-ink-2">{notice.text}</p>;

  return (
    <form onSubmit={onSubmit} className="space-y-4" noValidate>
      <FormError message={error} />
      <Field label="Name" htmlFor="name" error={fieldErrors.name}>
        <input id="name" name="name" autoComplete="name" required className={inputClass} />
      </Field>
      <Field label="Email" htmlFor="email" error={fieldErrors.email}>
        <input id="email" name="email" type="email" autoComplete="email" required className={inputClass} />
      </Field>
      <Field label="Password" htmlFor="password" hint="At least 8 characters." error={fieldErrors.password}>
        <input id="password" name="password" type="password" autoComplete="new-password" required minLength={8} className={inputClass} />
      </Field>
      <Button type="submit" className="w-full" disabled={busy}>
        {busy && <LoaderCircle className="size-4 animate-spin" aria-hidden />}
        Create account
      </Button>
    </form>
  );
}

export function ForgotForm() {
  const [done, setDone] = useState<{ devLink?: string } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const res = await apiFetch<{ devResetLink?: string }>("/api/auth/forgot-password", {
        method: "POST",
        body: { email: new FormData(e.currentTarget).get("email") },
      });
      setDone({ devLink: res.devResetLink });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }
  if (done) {
    return (
      <div className="space-y-3 rounded-md border border-line bg-surface p-4 text-sm text-ink-2">
        <p>If an account exists for that email, a password reset link has been sent.</p>
        {done.devLink && (
          <p className="text-xs text-ink-muted">
            Development mode (no email service configured):{" "}
            <a className="text-accent underline" href={done.devLink}>open the reset link</a>.
          </p>
        )}
      </div>
    );
  }
  return (
    <form onSubmit={onSubmit} className="space-y-4">
      <FormError message={error} />
      <Field label="Email" htmlFor="email">
        <input id="email" name="email" type="email" autoComplete="email" required className={inputClass} />
      </Field>
      <Button type="submit" className="w-full" disabled={busy}>Send reset link</Button>
    </form>
  );
}

export function ResetForm() {
  const params = useSearchParams();
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    if (form.get("password") !== form.get("confirm")) {
      setError("Passwords do not match");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await apiFetch("/api/auth/reset-password", {
        method: "POST",
        body: { token: params.get("token") ?? undefined, password: form.get("password") },
      });
      router.push("/dashboard");
      router.refresh();
    } catch (err) {
      setError(errorMessage(err));
      setBusy(false);
    }
  }
  return (
    <form onSubmit={onSubmit} className="space-y-4">
      <FormError message={error} />
      <Field label="New password" htmlFor="password" hint="At least 8 characters.">
        <input id="password" name="password" type="password" autoComplete="new-password" required minLength={8} className={inputClass} />
      </Field>
      <Field label="Confirm password" htmlFor="confirm">
        <input id="confirm" name="confirm" type="password" autoComplete="new-password" required className={inputClass} />
      </Field>
      <Button type="submit" className="w-full" disabled={busy}>Set new password</Button>
    </form>
  );
}

export function VerifyEmail() {
  const params = useSearchParams();
  const [state, setState] = useState<"idle" | "busy" | "done" | "error">("idle");
  const [error, setError] = useState<string | null>(null);
  const token = params.get("token");
  async function verify() {
    setState("busy");
    try {
      await apiFetch("/api/auth/verify-email", { method: "POST", body: { token } });
      setState("done");
    } catch (err) {
      setError(errorMessage(err));
      setState("error");
    }
  }
  if (!token) return <p className="text-sm text-ink-2">This verification link is missing its token.</p>;
  if (state === "done")
    return (
      <p className="text-sm text-ink-2">
        Email verified. <Link href="/dashboard" className="text-accent underline">Go to your dashboard</Link>.
      </p>
    );
  return (
    <div className="space-y-4">
      <FormError message={error} />
      <Button className="w-full" onClick={verify} disabled={state === "busy"}>Verify my email</Button>
    </div>
  );
}
