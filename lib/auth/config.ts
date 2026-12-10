/** "local" (email/password stored in Postgres) or "supabase" (Supabase Auth). */
export const AUTH_PROVIDER = process.env.AUTH_PROVIDER === "supabase" ? "supabase" : "local";

export const SESSION_COOKIE = "cf_session";
export const SESSION_DAYS = 30;

export const supabaseConfig = () => ({
  url: process.env.NEXT_PUBLIC_SUPABASE_URL ?? "",
  anonKey: process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY ?? "",
});

export const appUrl = () => (process.env.APP_URL ?? "http://localhost:3000").replace(/\/$/, "");

/** Emails listed in ADMIN_EMAILS get the ADMIN role when their account is created. */
export function isBootstrapAdmin(email: string) {
  return (process.env.ADMIN_EMAILS ?? "")
    .split(",")
    .map((e) => e.trim().toLowerCase())
    .filter(Boolean)
    .includes(email.toLowerCase());
}
