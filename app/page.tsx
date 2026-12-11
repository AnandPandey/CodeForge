import Link from "next/link";
import {
  ArrowRight, ArrowUpRight, Braces, CheckCheck, Code2, FileCode2, FlaskConical, Gauge, GitBranch, Layers, Lock, Map as MapIcon,
  Rocket, Server, ShieldCheck, Sparkles, Upload,
} from "lucide-react";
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
  { icon: Server, tone: "blue", title: "A real online judge", body: "Your code is compiled and run in a sandboxed container — Python, Java, C++ and JavaScript — with time and memory limits. Verdicts come from actual test results." },
  { icon: Lock, tone: "violet", title: "Hidden tests stay hidden", body: "Submissions run against hidden tests on the server. You see “6 of 8 passed”, never the hidden inputs." },
  { icon: Upload, tone: "amber", title: "Import contest problems", body: "Upload HTML pages (or a ZIP with test files) from your university contests. CodeForge extracts the statement and turns it into a judgeable problem." },
  { icon: MapIcon, tone: "teal", title: "Roadmap and study plans", body: "Seventeen DSA topics in learning order, plus structured plans that track progress from your accepted submissions." },
  { icon: Gauge, tone: "green", title: "Honest progress", body: "Streaks, topic completion and activity are computed from your real submissions — nothing pre-filled." },
  { icon: GitBranch, tone: "rose", title: "Sync to GitHub", body: "Connect your account and every accepted solution is committed to a repository you choose — private by default, organized by topic." },
] as const;

const LANGS = [
  { name: "Python", tone: "blue" },
  { name: "Java", tone: "rose" },
  { name: "C++", tone: "violet" },
  { name: "JavaScript", tone: "amber" },
] as const;

export default async function Landing() {
  const [user, s] = await Promise.all([getCurrentUser(), stats()]);
  const start = user ? "/dashboard" : "/roadmap";
  const originals = s.plans.find((p) => p.slug === "codeforge-originals");
  const STATS = [
    { label: "Problems in the catalog", value: s.problems, icon: Layers, tone: "blue" },
    { label: "Judged with hidden tests", value: s.judged, icon: CheckCheck, tone: "green" },
    { label: "Hidden test cases", value: s.hiddenTests, icon: FlaskConical, tone: "violet" },
    { label: "Languages", value: 4, icon: Code2, tone: "amber" },
  ] as const;
  return (
    <>
      <AppHeader />
      <main className="flex-1">
        <div className="hero-bg">
          <section className="mx-auto max-w-6xl px-4 pt-20 pb-14 sm:px-6">
            <div className="max-w-3xl space-y-6">
              <p className="tone-violet inline-flex items-center gap-2 rounded-full border border-line bg-surface/70 px-3 py-1 text-xs text-ink-2 backdrop-blur">
                <Sparkles className="tone-text size-3.5" aria-hidden /> Free coding practice with a real judge
                {originals && <span className="tone-chip rounded-full px-2 py-0.5 font-medium">{originals._count.problems} original problems</span>}
              </p>
              <h1 className="text-4xl leading-[1.1] font-semibold tracking-tight sm:text-6xl">
                Practice DSA — and the contest problems <span className="grad-text">LeetCode doesn&apos;t have</span>.
              </h1>
              <p className="max-w-2xl text-lg text-ink-2">
                Work through a structured roadmap of algorithm problems, or upload your university&apos;s past contest pages and solve them in the same
                workspace, judged against real test cases.
              </p>
              <div className="flex flex-wrap gap-3">
                <ButtonLink href={start} className="px-5 py-3 shadow-lg shadow-accent/25"><Rocket className="size-4" aria-hidden />Start practicing <ArrowRight className="size-4" aria-hidden /></ButtonLink>
                <ButtonLink href={user ? "/import" : "/signup?next=/import"} variant="secondary" className="px-5 py-3"><Upload className="size-4" aria-hidden />Import a contest problem</ButtonLink>
              </div>
              <ul className="flex flex-wrap items-center gap-2 pt-1" aria-label="Supported languages">
                {LANGS.map((l) => (
                  <li key={l.name} className={`tone-${l.tone} tone-chip inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium`}>
                    <span className="size-1.5 rounded-full bg-[var(--tone)]" aria-hidden />{l.name}
                  </li>
                ))}
              </ul>
            </div>
            <dl className="mt-14 grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4">
              {STATS.map((st) => (
                <div key={st.label} className={`tone-${st.tone} card-glow rounded-xl border border-line bg-surface/80 p-4 backdrop-blur`}>
                  <span className="tone-chip inline-flex size-8 items-center justify-center rounded-lg"><st.icon className="size-4" aria-hidden /></span>
                  <dd className="tone-text mt-3 text-3xl font-semibold tabular-nums">{st.value.toLocaleString("en-US")}</dd>
                  <dt className="mt-0.5 text-xs text-ink-muted">{st.label}</dt>
                </div>
              ))}
            </dl>
          </section>

          {/* Workspace preview: a static illustration of the editor layout. */}
          <section className="mx-auto max-w-6xl px-4 pb-4 sm:px-6" aria-label="Workspace preview (illustration)">
            <div className="overflow-hidden rounded-xl border border-line bg-surface shadow-2xl shadow-accent/10 ring-1 ring-white/5">
              <div className="flex items-center gap-2 border-b border-line bg-surface-2/60 px-4 py-2 text-xs text-ink-muted">
                <span className="size-2.5 rounded-full bg-hard/80" /><span className="size-2.5 rounded-full bg-medium/80" /><span className="size-2.5 rounded-full bg-easy/80" />
                <span className="ml-3">Workspace</span>
                <span className="tone-blue tone-chip ml-auto rounded px-1.5 py-0.5 font-mono">Python 3</span>
              </div>
              <div className="grid md:grid-cols-2">
                <div className="space-y-3 border-b border-line p-5 text-sm md:border-r md:border-b-0">
                  <p className="text-base font-semibold">Pair Sum Indices</p>
                  <p className="flex flex-wrap items-center gap-2 text-xs">
                    <span className="inline-flex items-center gap-1.5 rounded-full bg-easy/12 px-2 py-0.5 font-medium text-easy"><span className="size-1.5 rounded-full bg-easy" />Easy</span>
                    <span className="tone-violet tone-chip rounded px-1.5 py-0.5">Arrays &amp; Hashing</span>
                    <span className="tone-teal tone-chip rounded px-1.5 py-0.5">hash-map</span>
                  </p>
                  <p className="text-ink-2">
                    <span className="rounded bg-[color-mix(in_srgb,var(--color-hl-num)_14%,transparent)] px-1 font-semibold text-hl-num">Exactly one</span> pair of positions{" "}
                    <code className="rounded bg-surface-2 px-1.5 py-0.5 font-mono text-xs"><span className="tok-var">i</span> <span className="tok-op">&lt;</span> <span className="tok-var">j</span></code> sums to{" "}
                    <code className="rounded bg-surface-2 px-1.5 py-0.5 font-mono text-xs tok-var">target</code>.{" "}
                    <span className="rounded bg-accent-track px-1 font-semibold text-accent-strong">Return</span> it, in <span className="rounded bg-[color-mix(in_srgb,var(--color-hl-cplx)_14%,transparent)] px-1 font-mono text-xs font-semibold text-hl-cplx">O(n)</span> time.
                  </p>
                  <div className="space-y-2">
                    <p className="tone-in tone-text text-[11px] font-semibold tracking-wider uppercase">Input</p>
                    <pre className="tone-in tone-edge rounded-md border border-line bg-canvas p-3 font-mono text-xs text-ink-2">{"[3,8,11,15]\n19"}</pre>
                    <p className="tone-out tone-text text-[11px] font-semibold tracking-wider uppercase">Output</p>
                    <pre className="tone-out tone-edge rounded-md border border-line bg-canvas p-3 font-mono text-xs text-ink-2">{"[1,3]"}</pre>
                  </div>
                </div>
                <div className="flex flex-col">
                  <pre className="flex-1 bg-editor p-5 font-mono text-xs leading-relaxed text-ink-2">
                    <span className="tok-kw">class</span> <span className="tok-var">Solution</span>:{"\n"}
                    {"    "}<span className="tok-kw">def</span> <span className="tok-fn">pairSum</span>(<span className="tok-var">self</span>, nums, target):{"\n"}
                    {"        "}seen = {"{}"}{"\n"}
                    {"        "}<span className="tok-kw">for</span> i, x <span className="tok-kw">in</span> <span className="tok-fn">enumerate</span>(nums):{"\n"}
                    {"            "}<span className="tok-kw">if</span> target - x <span className="tok-kw">in</span> seen:{"\n"}
                    {"                "}<span className="tok-kw">return</span> [seen[target - x], i]{"\n"}
                    {"            "}seen[x] = i
                  </pre>
                  <div className="flex flex-wrap items-center gap-x-3 gap-y-1 border-t border-line bg-good/8 px-4 py-2.5 text-xs">
                    <span className="inline-flex items-center gap-1.5 font-semibold text-good"><CheckCheck className="size-4" aria-hidden />Accepted</span>
                    <span className="text-ink-muted">all tests incl. hidden · Python 3</span>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>

        <section className="mx-auto max-w-6xl space-y-8 px-4 py-20 sm:px-6">
          <div className="space-y-2">
            <p className="tone-violet tone-text text-xs font-semibold tracking-wider uppercase">Features</p>
            <h2 className="text-3xl font-semibold tracking-tight">Everything needed to practice <span className="grad-text">seriously</span></h2>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map((f) => (
              <div key={f.title} className={`tone-${f.tone} tone-bar card-glow space-y-2.5 rounded-xl border border-line bg-surface p-5`}>
                <span className="tone-chip inline-flex size-10 items-center justify-center rounded-xl"><f.icon className="size-5" aria-hidden /></span>
                <h3 className="font-medium">{f.title}</h3>
                <p className="text-sm leading-relaxed text-ink-muted">{f.body}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="mx-auto grid max-w-6xl gap-10 px-4 pb-20 sm:px-6 lg:grid-cols-2">
          <div className="space-y-4">
            <div className="space-y-1">
              <p className="tone-teal tone-text text-xs font-semibold tracking-wider uppercase">Learn in order</p>
              <h2 className="text-2xl font-semibold tracking-tight">The roadmap</h2>
            </div>
            <p className="text-sm text-ink-muted">Start with arrays and hashing; work toward graphs and dynamic programming.</p>
            <ol className="flex flex-wrap gap-2">
              {s.topics.map((t, i) => (
                <li key={t.slug}>
                  <Link href={`/roadmap/${t.slug}`} className={`hue-${i % 6} card-glow inline-flex items-center gap-2 rounded-lg border border-line bg-surface px-2.5 py-1.5 text-sm text-ink-2 hover:text-ink`}>
                    <span className="tone-chip grid size-5 place-items-center rounded-md text-[11px] font-semibold tabular-nums">{i + 1}</span>
                    {t.name}
                    <span className="tone-text text-xs font-medium tabular-nums">{t._count.problems}</span>
                  </Link>
                </li>
              ))}
            </ol>
          </div>
          <div className="space-y-4">
            <div className="space-y-1">
              <p className="tone-amber tone-text text-xs font-semibold tracking-wider uppercase">Curated sets</p>
              <h2 className="text-2xl font-semibold tracking-tight">Lists and study plans</h2>
            </div>
            <ul className="space-y-2.5">
              {s.plans.map((p, i) => (
                <li key={p.slug}>
                  <Link href={`/plans/${p.slug}`} className={`hue-${(i + 3) % 6} tone-edge card-glow group block rounded-xl border border-line bg-surface p-4`}>
                    <div className="flex items-center justify-between gap-3">
                      <span className="font-medium">{p.name}</span>
                      <span className="tone-chip inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium">
                        {p._count.problems} problems <ArrowUpRight className="size-3 opacity-0 transition-opacity group-hover:opacity-100" aria-hidden />
                      </span>
                    </div>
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
              <p className="tone-amber tone-text text-xs font-semibold tracking-wider uppercase">Contest importer</p>
              <h2 className="text-3xl font-semibold tracking-tight">Your university&apos;s contests, <span className="grad-text">judged for real</span></h2>
              <p className="text-ink-2">
                Save a problem page from your contest system and drop it in. CodeForge parses the title, statement, input/output format, constraints,
                samples and limits — and tells you exactly which fields it could not find. Add hidden tests by hand, as JSON, or as a ZIP of
                <code className="mx-1 rounded bg-surface-2 px-1.5 py-0.5 font-mono text-sm"><span className="tok-num">1</span>.in</code>/<code className="mx-1 rounded bg-surface-2 px-1.5 py-0.5 font-mono text-sm"><span className="tok-num">1</span>.out</code>files.
              </p>
              <p className="text-sm text-ink-muted">
                Uploaded HTML is never executed. Problems with only sample tests are clearly marked: passing samples is not treated as an official “Accepted”.
              </p>
              <ButtonLink href={user ? "/import" : "/signup?next=/import"}><FileCode2 className="size-4" aria-hidden />Import problems</ButtonLink>
            </div>
            <ol className="space-y-3 text-sm">
              {["Upload .html, .htm or .zip files (drag and drop works)", "Review the extracted problem; fix anything that was missed", "Keep examples as visible samples; add hidden judge tests", "Start solving in the same workspace as curated problems"].map((step, i) => (
                <li key={step} className={`hue-${i % 6} card-glow flex items-center gap-3 rounded-xl border border-line bg-canvas p-3.5`}>
                  <span className="tone-chip grid size-8 shrink-0 place-items-center rounded-full text-sm font-semibold">{i + 1}</span>
                  <span className="text-ink-2">{step}</span>
                </li>
              ))}
            </ol>
          </div>
        </section>

        <section className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
          <div className="cta-band relative overflow-hidden rounded-2xl px-6 py-12 text-center sm:px-12">
            <Braces className="tone-blue tone-text mx-auto size-8 opacity-80" aria-hidden />
            <h2 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">Ready to write your first accepted solution?</h2>
            <p className="mx-auto mt-3 max-w-xl text-ink-2">Free, no credit card. Pick a problem, write code in the browser, and get a real verdict in seconds.</p>
            <div className="mt-7 flex flex-wrap justify-center gap-3">
              <ButtonLink href={user ? "/problems" : "/signup"} className="px-5 py-3 shadow-lg shadow-accent/25">{user ? "Browse problems" : "Create a free account"} <ArrowRight className="size-4" aria-hidden /></ButtonLink>
              <ButtonLink href="/roadmap" variant="secondary" className="px-5 py-3"><ShieldCheck className="size-4" aria-hidden />See the roadmap</ButtonLink>
            </div>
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
