"use client";

import { useEffect, useState } from "react";
import { MailCheck } from "lucide-react";

/** Local-auth development helper: shows the verification link that would have been emailed. */
export function DevVerifyNotice({ verified }: { verified: boolean }) {
  const [link, setLink] = useState<string | null>(null);
  useEffect(() => {
    try {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setLink(sessionStorage.getItem("cf-dev-verify"));
    } catch {
      /* ignore */
    }
  }, []);
  if (verified || !link) return null;
  return (
    <div className="flex items-start gap-3 rounded-lg border border-line bg-surface p-3 text-sm text-ink-2">
      <MailCheck className="mt-0.5 size-4 shrink-0 text-accent" aria-hidden />
      <p>
        Please verify your email. No email service is configured in development, so here is the link that was logged on the server:{" "}
        <a href={link} className="text-accent underline" onClick={() => sessionStorage.removeItem("cf-dev-verify")}>verify email</a>.
      </p>
    </div>
  );
}
