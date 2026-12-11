import Link from "next/link";
import { ArrowRight, Braces, FileCode2, Gauge, Lock, Map as MapIcon, Server, ShieldCheck, Upload } from "lucide-react";
import { prisma } from "@/lib/prisma";
import { getCurrentUser } from "@/lib/auth";
import { AppHeader } from "@/components/layout/app-header";
import { ButtonLink } from "@/components/ui/form";

export const dynamic = "force-dynamic";

async function stats() {
  const [problems, judged, hiddenTests, topics, plans] = await Promise.all([
    prisma.problem.count({ where: { visibility: "PUBLIC", isDraft: false } }),
    prisma.problem.count({ where: { visibility: "PUBLIC", isDraft: false, testCases: { some: {} } } }),
    prisma.testCase.count({ where: { isSample: false, problem: { visibility: "PUBLIC", isDraft: false } } }),
    prisma.topic.findMany({ orderBy: { order: "asc" }, select: { slug: true, name: true, _count: { select: { problems: true } } } }),
    prisma.collection.findMany({ where: { visibility: "PUBLIC", problems: { some: {} } }, orderBy: [{ kind: "asc" }, { order: "asc" }], select: { slug: true, name: true, description: true, _count: { select: { problems: true } } } }),
  ]);
  return { problems, judged, hiddenTests, topics, plans };
}

const FEATURES = [
  { icon: Server, title: "A real online judge", body: "Your code is compiled and run in a sandboxed container — Python, Java, C++ and JavaScript — with time and memory limits. Verdicts come from actual test results." },
  { icon: Lock, title: "Hidden tests stay hidden", body: "Submissions run against hidden tests on the server. You see “6 of 8 passed”, never the hidden inputs." },
  { icon: Upload, title: "Import contest problems", body: "Upload HTML pages (or a ZIP with test files) from your university contests. CodeForge extracts the statement and turns it into a judgeable problem." },
  { icon: MapIcon, title: "Roadmap and study plans", body: "Seventeen DSA topics in learning order, plus structured plans that track progress from your accepted submissions." },
  { icon: Gauge, title: "Honest progress", body: "Streaks, topic completion and activity are computed from your real submissions — nothing pre-filled." },
  { icon: ShieldCheck, title: "Free and self-hostable", body: "Open-source stack. Runs entirely on your machine with Docker Compose — no paid APIs, no credit card." },
];

export default async function Landing() {
  const [user, s] = await Promise.all([getCurrentUser(), stats()]);
  const start = user ? "/dashboard" : "/roadmap";
  return (
    <>
      <AppHeader />
      <main className="flex-1">
        <section className="mx-auto max-w-6xl px-4 pt-20 pb-16 sm:px-6">
          <div className="max-w-3xl space-y-6">
            <p className="inline-flex items-center gap-2 rounded-full border border-line px-3 py-1 text-xs text-ink-muted">
              <Braces className="size-3.5 text-accent" aria-hidden /> Free coding practice with a real judge
            </p>
            <h1 className="text-4xl leading-tight font-semibold tracking-tight sm:text-5xl">
              Practice DSA — and the contest problems <span className="text-accent">LeetCode doesn&apos;t have</span>.
            </h1>
            <p className="max-w-2xl text-lg text-ink-2">
              Work through a structured roadmap of algorithm problems, or upload your university&apos;s past contest pages and solve them in the same
              workspace, judged against real test cases.
            </p>
            <div className="flex flex-wrap gap-3">
              <ButtonLink href={start} className="px-4 py-2.5">Start practicing <ArrowRight className="size-4" aria-hidden /></ButtonLink>
              <ButtonLink href={user ? "/import" : "/signup?next=/import"} variant="secondary" className="px-4 py-2.5"><Upload className="size-4" aria-hidden />Import a contest problem</ButtonLink>
            </div>
          </div>
          <dl className="mt-14 grid max-w-3xl grid-cols-2 gap-6 sm:grid-cols-3">
            {[
              ["Problems in the catalog", s.problems],
              ["Judged with hidden tests", s.judged],
              ["Languages", 4],
            ].map(([label, v]) => (
              <div key={label}>
                <dt className="text-xs text-ink-muted">{label}</dt>
                <dd className="mt-1 text-2xl font-semibold tabular-nums">{v}</dd>
              </div>
            ))}
          </dl>
        </section>

        {/* Workspace preview: a static illustration of the editor layout. */}
        <section className="mx-auto max-w-6xl px-4 sm:px-6" aria-label="Workspace preview">
          <div className="overflow-hidden rounded-xl border border-line bg-surface shadow-2xl">
            <div className="flex items-center gap-2 border-b border-line px-4 py-2 text-xs text-ink-muted">
              <span className="size-2.5 rounded-full bg-line-strong" /><span className="size-2.5 rounded-full bg-line-strong" /><span className="size-2.5 rounded-full bg-line-strong" />
              <span className="ml-3">Workspace</span>
            </div>
            <div className="grid md:grid-cols-2">
              <div className="space-y-3 border-b border-line p-5 text-sm md:border-r md:border-b-0">
                <p className="font-semibold">Pair Sum Indices</p>
                <p className="text-xs"><span className="text-easy">●</span> <span className="text-ink-muted">Easy · Arrays &amp; Hashing</span></p>
                <p className="text-ink-2">Exactly one pair of positions <code className="font-mono text-xs">i &lt; j</code> sums to <code className="font-mono text-xs">target</code>. Return it.</p>
                <pre className="rounded-md bg-canvas p-3 font-mono text-xs text-ink-2">{"[3,8,11,15]\n19"}</pre>
              </div>
              <div className="flex flex-col">
                <pre className="flex-1 bg-editor p-5 font-mono text-xs leading-relaxed text-ink-2">
{`class Solution:
    def pairSum(self, nums, target):
        seen = {}
        for i, x in enumerate(nums):
            if target - x in seen:
                return [seen[target - x], i]
            seen[x] = i`}
                </pre>
                <div className="flex items-center gap-2 border-t border-line px-4 py-2.5 text-xs">
                  <span className="text-good">●</span><span className="text-ink">Accepted</span>
                  <span className="text-ink-muted">· all tests incl. hidden · Python 3</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-6xl space-y-6 px-4 py-20 sm:px-6">
          <h2 className="text-2xl font-semibold tracking-tight">Everything needed to practice seriously</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map((f) => (
              <div key={f.title} className="space-y-2 rounded-xl border border-line bg-surface p-5">
                <f.icon className="size-5 text-accent" aria-hidden />
                <h3 className="font-medium">{f.title}</h3>
                <p className="text-sm text-ink-muted">{f.body}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="mx-auto grid max-w-6xl gap-10 px-4 pb-20 sm:px-6 lg:grid-cols-2">
          <div className="space-y-4">
            <h2 className="text-2xl font-semibold tracking-tight">The roadmap</h2>
            <p className="text-sm text-ink-muted">Start with arrays and hashing; work toward graphs and dynamic programming.</p>
            <ol className="flex flex-wrap gap-2">
              {s.topics.map((t, i) => (
                <li key={t.slug}>
                  <Link href={`/roadmap/${t.slug}`} className="inline-flex items-center gap-2 rounded-md border border-line bg-surface px-2.5 py-1.5 text-sm text-ink-2 hover:border-line-strong hover:text-ink">
                    <span className="text-xs tabular-nums text-ink-muted">{i + 1}</span>{t.name}
                    <span className="text-xs text-ink-muted">{t._count.problems}</span>
                  </Link>
                </li>
              ))}
            </ol>
          </div>
          <div className="space-y-4">
            <h2 className="text-2xl font-semibold tracking-tight">Lists and study plans</h2>
            <ul className="space-y-2">
              {s.plans.map((p) => (
                <li key={p.slug}>
                  <Link href={`/plans/${p.slug}`} className="block rounded-xl border border-line bg-surface p-4 hover:border-line-strong">
                    <div className="flex items-center justify-between"><span className="font-medium">{p.name}</span><span className="text-xs text-ink-muted">{p._count.problems} problems</span></div>
                    <p className="mt-1 line-clamp-2 text-sm text-ink-muted">{p.description}</p>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section className="border-y border-line bg-surface">
          <div className="mx-auto grid max-w-6xl gap-8 px-4 py-16 sm:px-6 lg:grid-cols-2">
            <div className="space-y-4">
              <h2 className="text-2xl font-semibold tracking-tight">Your university&apos;s contests, judged for real</h2>
              <p className="text-ink-2">
                Save a problem page from your contest system and drop it in. CodeForge parses the title, statement, input/output format, constraints,
                samples and limits — and tells you exactly which fields it could not find. Add hidden tests by hand, as JSON, or as a ZIP of
                <code className="mx-1 font-mono text-sm">1.in</code>/<code className="mx-1 font-mono text-sm">1.out</code>files.
              </p>
              <p className="text-sm text-ink-muted">
                Uploaded HTML is never executed. Problems with only sample tests are clearly marked: passing samples is not treated as an official “Accepted”.
              </p>
              <ButtonLink href={user ? "/import" : "/signup?next=/import"}><FileCode2 className="size-4" aria-hidden />Import problems</ButtonLink>
            </div>
            <ol className="space-y-3 text-sm">
              {["Upload .html, .htm or .zip files (drag and drop works)", "Review the extracted problem; fix anything that was missed", "Keep examples as visible samples; add hidden judge tests", "Start solving in the same workspace as curated problems"].map((step, i) => (
                <li key={step} className="flex gap-3 rounded-lg border border-line bg-canvas p-3">
                  <span className="grid size-6 shrink-0 place-items-center rounded-full bg-accent/15 text-xs text-accent">{i + 1}</span>
                  <span className="text-ink-2">{step}</span>
                </li>
              ))}
            </ol>
          </div>
        </section>
      </main>
      <footer className="mx-auto w-full max-w-6xl px-4 py-10 text-xs text-ink-muted sm:px-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <p>CodeForge — open-source coding practice. Problem statements are original; external links credit similar public problems.</p>
          <nav className="flex gap-4">
            <Link href="/problems" className="hover:text-ink">Problems</Link>
            <Link href="/roadmap" className="hover:text-ink">Roadmap</Link>
            <Link href="/contests" className="hover:text-ink">Contest Archive</Link>
            {!user && <Link href="/login" className="hover:text-ink">Log in</Link>}
          </nav>
        </div>
      </footer>
    </>
  );
}
