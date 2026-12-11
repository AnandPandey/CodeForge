import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getCurrentUser } from "@/lib/auth";
import { getWorkspaceData } from "@/lib/problems";
import { EditorialPanel, ProblemStatement } from "@/components/workspace/problem-statement";
import { Workspace } from "@/components/workspace/workspace";
import { ReferenceProblem } from "@/components/workspace/reference-problem";

export const metadata: Metadata = { title: "Solve" };

export default async function ProblemPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const user = await getCurrentUser();
  const data = await getWorkspaceData(user, slug);
  if (!data) notFound();
  const { problem, savedCode, note, related } = data;
  // Catalog entries without tests cannot be run or judged: show the reference page instead of an editor.
  if (!problem.hasTests && problem.source === "CURATED") return <ReferenceProblem problem={problem} signedIn={Boolean(user)} note={note} />;
  const hasEditorial = problem.hints.length > 0 || Boolean(problem.editorial);
  return (
    <Workspace
      problem={{
        id: problem.id,
        slug: problem.slug,
        mode: problem.mode,
        functionSpec: problem.functionSpec,
        starterTemplates: problem.starterTemplates,
        sampleTestCases: problem.sampleTestCases.map(({ id, input, expectedOutput }) => ({ id, input, expectedOutput })),
        hiddenTestCount: problem.hiddenTestCount,
        source: problem.source,
        canEdit: problem.canEdit,
      }}
      savedCode={savedCode}
      note={note}
      signedIn={Boolean(user)}
      preferredLanguage={user?.preferredLanguage ?? "PYTHON"}
      statement={<ProblemStatement problem={problem} signedIn={Boolean(user)} related={related} />}
      editorial={hasEditorial ? <EditorialPanel hints={problem.hints} editorial={problem.editorial} /> : null}
    />
  );
}
