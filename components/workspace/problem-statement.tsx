import Link from "next/link";
import { Clock, Cpu, ExternalLink, Pencil, TriangleAlert } from "lucide-react";
import { isClassSig, isRoundtripSig, type Param, type ProblemSig } from "@/lib/judge/spec";
import type { ProblemDetail } from "@/lib/problems";
import type { Difficulty } from "@/app/generated/prisma/enums";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import { StatusBadge } from "@/components/ui/status-badge";
import { Markdown } from "@/components/markdown";
import { BookmarkButton } from "@/components/problems/bookmark-button";

type Example = { input: string; output: string; explanation?: string };

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="space-y-2">
      <h2 className="text-sm font-semibold text-ink">{title}</h2>
      {children}
    </section>
  );
}

const params = (ps: Param[]) => ps.map((p) => `${p.name}: ${p.type}`).join(", ");
function signatureText(spec: ProblemSig): string {
  if (isClassSig(spec)) {
    return [`${spec.className}(${params(spec.constructorParams)})`, ...spec.methods.map((m) => `${m.name}(${params(m.params)}) → ${m.returnType}`)].join("\n");
  }
  if (isRoundtripSig(spec)) return [`${spec.encode}(value: ${spec.valueType}) → string`, `${spec.decode}(data: string) → ${spec.valueType}`].join("\n");
  return `${spec.name}(${params(spec.params)}) → ${spec.returnType}${spec.returnType === "void" ? `  (answer: final state of ${spec.params[spec.outputParam ?? 0].name})` : ""}`;
}

const pre = "overflow-x-auto rounded-md border border-line bg-surface p-3 font-mono text-[13px] leading-relaxed whitespace-pre-wrap text-ink-2";

export function ProblemStatement({
  problem,
  signedIn,
  related,
}: {
  problem: ProblemDetail;
  signedIn: boolean;
  related: { slug: string; title: string; difficulty: Difficulty }[];
}) {
  const examples = (problem.examples as Example[]) ?? [];
  const spec = problem.functionSpec as ProblemSig | null;
  return (
    <article className="space-y-6 p-5">
      <header className="space-y-3">
        <div className="flex items-start justify-between gap-3">
          <h1 className="text-xl font-semibold tracking-tight">
            {problem.label && <span className="mr-2 text-ink-muted">{problem.label}.</span>}
            {problem.title}
          </h1>
          <div className="flex shrink-0 items-center gap-1">
            {signedIn && <BookmarkButton problemId={problem.id} initial={problem.bookmarked} size="md" />}
            {problem.canEdit && (
              <Link href={`/problems/${problem.slug}/edit`} className="inline-flex items-center gap-1 rounded-md px-2 py-1.5 text-xs text-ink-muted hover:bg-surface-2 hover:text-ink">
                <Pencil className="size-3.5" aria-hidden /> Edit
              </Link>
            )}
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-xs text-ink-muted">
          <DifficultyBadge difficulty={problem.difficulty} />
          {problem.state?.solved ? <StatusBadge status="ACCEPTED" /> : problem.state?.lastStatus && <StatusBadge status={problem.state.lastStatus} />}
          <span className="inline-flex items-center gap-1"><Clock className="size-3.5" aria-hidden /> {problem.timeLimitMs} ms</span>
          <span className="inline-flex items-center gap-1"><Cpu className="size-3.5" aria-hidden /> {Math.round(problem.memoryLimitKb / 1024)} MB</span>
          {problem.contest && <Link href={`/contests/${problem.contest.slug}`} className="hover:text-ink-2">{problem.contest.title}</Link>}
          {problem.externalUrl && (
            <a href={problem.externalUrl} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 hover:text-ink-2">
              <ExternalLink className="size-3.5" aria-hidden /> Source
            </a>
          )}
        </div>
        {(problem.topics.length > 0 || problem.tags.length > 0) && (
          <div className="flex flex-wrap gap-1">
            {problem.topics.map((t) => (
              <Link key={t.slug} href={`/roadmap/${t.slug}`} className="rounded bg-surface-2 px-1.5 py-0.5 text-xs text-ink-2 hover:text-ink">{t.name}</Link>
            ))}
            {problem.tags.map((t) => (
              <Link key={t} href={`/problems?tag=${encodeURIComponent(t)}`} className="rounded border border-line px-1.5 py-0.5 text-xs text-ink-muted hover:text-ink">{t}</Link>
            ))}
          </div>
        )}
      </header>

      {problem.hiddenTestCount === 0 && (
        <div className="flex gap-2.5 rounded-lg border border-warning/40 bg-warning/5 p-3 text-xs text-ink-2">
          <TriangleAlert className="mt-0.5 size-4 shrink-0 text-warning" aria-hidden />
          <p>
            Only sample tests are configured for this problem, so submissions are checked against the samples only and cannot be
            officially accepted. CodeForge cannot guarantee correctness without the official judge tests.
            {problem.canEdit && <> <Link href={`/problems/${problem.slug}/edit#tests`} className="text-accent underline">Add hidden tests</Link>.</>}
          </p>
        </div>
      )}

      <Markdown>{problem.statement}</Markdown>

      {problem.mode === "FUNCTION" && spec && (
        <Section title={isClassSig(spec) ? "Class" : isRoundtripSig(spec) ? "Codec" : "Function"}>
          <p className="text-xs text-ink-muted">
            {isClassSig(spec)
              ? "Implement this class. The judge calls the operations in the order the test lists them."
              : isRoundtripSig(spec)
                ? "Implement both methods. The judge encodes with one instance, decodes with another and compares the result with the original."
                : <>Implement <code className="font-mono">Solution.{spec.name}</code>. Input parsing and output are handled for you.</>}{" "}
            Tests write each argument as JSON; linked lists, trees and nodes use LeetCode&apos;s conventions.
          </p>
          <pre className={pre}>{signatureText(spec)}</pre>
        </Section>
      )}
      {problem.inputFormat && <Section title="Input"><Markdown>{problem.inputFormat}</Markdown></Section>}
      {problem.outputFormat && <Section title="Output"><Markdown>{problem.outputFormat}</Markdown></Section>}

      {examples.map((ex, i) => (
        <Section key={i} title={`Example ${i + 1}`}>
          <div className="space-y-2">
            <div>
              <p className="mb-1 text-xs text-ink-muted">Input</p>
              <pre className={pre}>{ex.input}</pre>
            </div>
            <div>
              <p className="mb-1 text-xs text-ink-muted">Output</p>
              <pre className={pre}>{ex.output}</pre>
            </div>
            {ex.explanation && (
              <div className="text-sm text-ink-2">
                <span className="text-xs text-ink-muted">Explanation</span>
                <Markdown>{ex.explanation}</Markdown>
              </div>
            )}
          </div>
        </Section>
      ))}

      {problem.constraints && <Section title="Constraints"><Markdown>{problem.constraints}</Markdown></Section>}

      {related.length > 0 && (
        <Section title="Related problems">
          <ul className="space-y-1.5">
            {related.map((r) => (
              <li key={r.slug} className="flex items-center justify-between gap-3 text-sm">
                <Link href={`/problems/${r.slug}`} className="text-ink-2 hover:text-accent">{r.title}</Link>
                <DifficultyBadge difficulty={r.difficulty} />
              </li>
            ))}
          </ul>
        </Section>
      )}
      {problem.attribution && <p className="border-t border-line pt-4 text-xs text-ink-muted">{problem.attribution}</p>}
    </article>
  );
}

export function EditorialPanel({ hints, editorial }: { hints: string[]; editorial: string | null }) {
  return (
    <div className="space-y-6 p-5">
      {hints.length > 0 && (
        <Section title="Hints">
          <div className="space-y-2">
            {hints.map((h, i) => (
              <details key={i} className="rounded-lg border border-line px-3 py-2">
                <summary className="cursor-pointer text-sm text-ink-2">Hint {i + 1}</summary>
                <div className="pt-2"><Markdown>{h}</Markdown></div>
              </details>
            ))}
          </div>
        </Section>
      )}
      {editorial && (
        <Section title="Editorial">
          <details className="rounded-lg border border-line px-3 py-2">
            <summary className="cursor-pointer text-sm text-ink-2">Reveal the approach</summary>
            <div className="pt-2"><Markdown>{editorial}</Markdown></div>
          </details>
        </Section>
      )}
    </div>
  );
}
