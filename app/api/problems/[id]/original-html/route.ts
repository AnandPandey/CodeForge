import { route } from "@/lib/api";
import { prisma } from "@/lib/prisma";
import { requireUser } from "@/lib/auth";
import { requireEditableProblem } from "@/lib/access";
import { sanitizeImportedHtml } from "@/lib/importer/sanitize";

type Ctx = { params: Promise<{ id: string }> };

/**
 * The owner's original uploaded HTML, sanitized, served with a CSP that forbids
 * scripts. The UI shows it inside a sandboxed iframe as a second layer of defence.
 */
export const GET = route<Ctx>(async (_req, { params }) => {
  const user = await requireUser();
  const { id } = await requireEditableProblem(user, (await params).id);
  const p = await prisma.problem.findUniqueOrThrow({ where: { id }, select: { originalHtml: true } });
  return new Response(sanitizeImportedHtml(p.originalHtml ?? "<p>No original HTML stored.</p>"), {
    headers: {
      "content-type": "text/html; charset=utf-8",
      "content-security-policy": "default-src 'none'; img-src data:; style-src 'unsafe-inline'; sandbox",
      "x-content-type-options": "nosniff",
    },
  });
});
