import Link from "next/link";
import { ArrowDownToLine, ArrowUpFromLine, ArrowUpRight, Braces, Clock, Cpu, ExternalLink, FlaskConical, Lightbulb, Link2, Pencil, Ruler, TriangleAlert } from "lucide-react";
import { isClassSig, isRoundtripSig, type Param, type ProblemSig } from "@/lib/judge/spec";
import type { ProblemDetail } from "@/lib/problems";
import type { Difficulty } from "@/app/generated/prisma/enums";
import { DifficultyBadge } from "@/components/ui/difficulty-badge";
import { StatusBadge } from "@/components/ui/status-badge";
import { Markdown } from "@/components/markdown";
import { BookmarkButton } from "@/components/problems/bookmark-button";

type Example = { input: string; output: string; explanation?: string };

type Tone = "accent" | "in" | "out" | "example" | "limits" | "related" | "hint";

/** Section with a tinted icon chip: each kind of information keeps one color across the page. */
function Section({ title, icon: Icon, tone = "accent", children }: { title: string; icon?: React.ComponentType<{ className?: string }>; tone?: Tone; children: React.ReactNode }) {
  return (
    <section className={`space-y-3 tone-${tone}`}>
      <h2 className="flex items-center gap-2 text-sm font-semibold text-ink">
        {Icon && (
          <span className="tone-chip inline-flex size-6 items-center justify-center rounded-md">
            <Icon className="size-3.5" aria-hidden />
          </span>
        )}
        {title}
      </h2>
      {children}
    </section>
  );
}

/** A labelled sample block with a colored edge (blue = input, green = output). */
function IoBlock({ label, tone, children }: { label: string; tone: "in" | "out"; children: string }) {
  return (
    <div className={`tone-${tone}`}>
      <p className="tone-text mb-1 text-[11px] font-semibold tracking-wider uppercase">{label}</p>
      <pre className={`${pre} tone-edge`}>{children}</pre>
    </div>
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

      <Markdown highlight>{problem.statement}</Markdown>

      {problem.mode === "FUNCTION" && spec && (
        <Section title={isClassSig(spec) ? "Class" : isRoundtripSig(spec) ? "Codec" : "Function"} icon={Braces} tone="accent">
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
      {problem.inputFormat && <Section title="Input" icon={ArrowDownToLine} tone="in"><Markdown highlight>{problem.inputFormat}</Markdown></Section>}
      {problem.outputFormat && <Section title="Output" icon={ArrowUpFromLine} tone="out"><Markdown highlight>{problem.outputFormat}</Markdown></Section>}

      {examples.map((ex, i) => (
        <Section key={i} title={`Example ${i + 1}`} icon={FlaskConical} tone="example">
          <div className="space-y-3">
            <IoBlock label="Input" tone="in">{ex.input}</IoBlock>
            <IoBlock label="Output" tone="out">{ex.output}</IoBlock>
            {ex.explanation && (
              <div className="tone-hint tone-card flex gap-2.5 rounded-lg p-3">
                <Lightbulb className="tone-text mt-0.5 size-4 shrink-0" aria-hidden />
                <div className="min-w-0 text-sm">
                  <p className="tone-text mb-0.5 text-[11px] font-semibold tracking-wider uppercase">Explanation</p>
                  <Markdown highlight>{ex.explanation}</Markdown>
                </div>
              </div>
            )}
          </div>
        </Section>
      ))}

      {problem.constraints && <Section title="Constraints" icon={Ruler} tone="limits"><Markdown highlight className="constraints">{problem.constraints}</Markdown></Section>}

      {related.length > 0 && (
        <Section title="Related problems" icon={Link2} tone="related">
          <ul className="space-y-2">
            {related.map((r) => (
              <li key={r.slug}>
                <Link
                  href={`/problems/${r.slug}`}
                  className="group flex items-center justify-between gap-4 rounded-lg border border-line bg-surface px-3.5 py-2.5 transition-colors hover:border-line-strong hover:bg-surface-2"
                >
                  <span className="min-w-0 text-sm leading-snug font-medium text-ink group-hover:text-accent-strong">{r.title}</span>
                  <span className="flex shrink-0 items-center gap-2">
                    <DifficultyBadge difficulty={r.difficulty} />
                    <ArrowUpRight className="size-3.5 text-ink-muted opacity-0 transition-opacity group-hover:opacity-100" aria-hidden />
                  </span>
                </Link>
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
        <Section title="Hints" icon={Lightbulb} tone="hint">
          <div className="space-y-2">
            {hints.map((h, i) => (
              <details key={i} className="rounded-lg border border-line px-3 py-2">
                <summary className="cursor-pointer text-sm text-ink-2">Hint {i + 1}</summary>
                <div className="pt-2"><Markdown highlight>{h}</Markdown></div>
              </details>
            ))}
          </div>
        </Section>
      )}
      {editorial && (
        <Section title="Editorial" icon={Braces} tone="accent">
          <details className="rounded-lg border border-line px-3 py-2">
            <summary className="cursor-pointer text-sm text-ink-2">Reveal the approach</summary>
            <div className="pt-2"><Markdown highlight>{editorial}</Markdown></div>
          </details>
        </Section>
      )}
    </div>
  );
}
