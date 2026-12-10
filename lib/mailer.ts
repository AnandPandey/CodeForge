import "server-only";

/**
 * Local-mode email delivery. CodeForge ships without a paid email provider:
 * messages are written to the server log, and in development the link is also
 * returned to the browser so the flow can be completed without SMTP.
 * (With AUTH_PROVIDER=supabase, Supabase sends the emails instead.)
 */
export async function sendMail(to: string, subject: string, link: string) {
  console.info(`[mail] to=${to} subject="${subject}" link=${link}`);
  return process.env.NODE_ENV === "production" ? undefined : link;
}
