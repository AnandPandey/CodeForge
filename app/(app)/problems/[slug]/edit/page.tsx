import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Code, FileCode2 } from "lucide-react";
import { requireUserPage } from "@/lib/auth";
import { canEditProblem } from "@/lib/access";
import { getProblemForEdit } from "@/lib/problems";
import { getEditorLookups } from "@/lib/editor-data";
import type { ProblemSig } from "@/lib/judge/spec";
import { PageHeader } from "@/components/layout/page-header";
import type { Example } from "@/components/problems/examples-editor";
import { ProblemForm, Section } from "@/components/problems/problem-form";
import type { Templates } from "@/components/problems/starter-editor";
import { TestCaseManager } from "@/components/problems/test-case-manager";
import { DeleteButton } from "@/components/ui/delete-button";
import { ButtonLink } from "@/components/ui/form";

export const metadata: Metadata = { title: "Edit problem" };

export default async function EditProblemPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const user = await requireUserPage(`/problems/${slug}/edit`);
  const problem = await getProblemForEdit(slug);
  if (!problem || !canEditProblem(user, problem)) notFound();
  const { contests, topics } = await getEditorLookups(user);
  const back = problem.contest ? { href: `/contests/${problem.contest.slug}`, label: problem.contest.title } : { href: "/problems", label: "Problems" };
  const examples = problem.examples as Example[];

  return (
    <div className="mx-auto max-w-4xl space-y-6 px-4 py-8 sm:px-6">
      <PageHeader
        title={problem.title}
        description="Edit the problem and manage its test cases."
        back={back}
        actions={
          <>
            {problem.originalHtml && (
              <ButtonLink variant="ghost" href={`/api/problems/${problem.id}/original-html`} target="_blank">
                <FileCode2 className="size-4" aria-hidden /> Original HTML
              </ButtonLink>
            )}
            <ButtonLink href={`/problems/${problem.slug}`}>
              <Code className="size-4" aria-hidden /> Start solving
            </ButtonLink>
            <DeleteButton
              endpoint={`/api/problems/${problem.id}`}
              redirectTo={back.href}
              label="Delete problem"
              confirmText={`Delete "${problem.title}"? Its test cases, submissions and progress are deleted too.`}
            />
          </>
        }
      />
      <Section id="tests" title="Test cases" description="Samples are shown to solvers and used by Run. Submit runs samples + hidden tests; a problem is solved only when all pass.">
        <TestCaseManager problemId={problem.id} initial={problem.testCases} examples={examples} hasReference={Boolean(problem.referenceCode)} />
      </Section>
      <ProblemForm
        editing
        contests={contests}
        topics={topics}
        isAdmin={user.role === "ADMIN"}
        cancelHref={back.href}
        initial={{
          id: problem.id,
          slug: problem.slug,
          contestId: problem.contestId,
          label: problem.label,
          order: problem.order,
          title: problem.title,
          difficulty: problem.difficulty,
          mode: problem.mode,
          topics: problem.topics,
          tags: problem.tags,
          statement: problem.statement,
          inputFormat: problem.inputFormat,
          outputFormat: problem.outputFormat,
          constraints: problem.constraints,
          hints: problem.hints,
          editorial: problem.editorial,
          externalUrl: problem.externalUrl,
          attribution: problem.attribution,
          examples,
          functionSpec: problem.functionSpec as ProblemSig | null,
          starterTemplates: problem.starterTemplates as Templates,
          checker: problem.checker,
          specialJudge: problem.specialJudge,
          timeLimitMs: problem.timeLimitMs,
          memoryLimitKb: problem.memoryLimitKb,
          visibility: problem.visibility,
          isDraft: problem.isDraft,
          referenceLanguage: problem.referenceLanguage,
          referenceCode: problem.referenceCode,
          source: problem.source,
        }}
      />
    </div>
  );
}
