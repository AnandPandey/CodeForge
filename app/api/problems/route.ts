import { json, parseBody, parseQuery, route } from "@/lib/api";
import { getCurrentUser, requireUser } from "@/lib/auth";
import { listProblems, type ProblemFilters } from "@/lib/problems";
import { createProblem, problemCreateWithTests } from "@/lib/problem-write";
import { problemQuerySchema } from "@/lib/validation";

export const GET = route(async (req) => {
  const viewer = await getCurrentUser();
  const result = await listProblems(viewer, parseQuery(req, problemQuerySchema) as ProblemFilters);
  return json(result);
});

export const POST = route(async (req) => {
  const user = await requireUser();
  const problem = await createProblem(user, await parseBody(req, problemCreateWithTests));
  return json({ problem }, 201);
});
