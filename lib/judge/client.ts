import "server-only";

export type JudgeLanguage = "python" | "java" | "cpp" | "javascript";
export type JudgeRunStatus =
  | "OK"
  | "TIME_LIMIT_EXCEEDED"
  | "MEMORY_LIMIT_EXCEEDED"
  | "OUTPUT_LIMIT_EXCEEDED"
  | "RUNTIME_ERROR";

export type JudgeResponse = {
  compile: { ok: boolean; output: string };
  results: {
    id: number | string;
    status: JudgeRunStatus;
    stdout: string;
    stderr: string;
    exitCode: number | null;
    timeMs: number;
    memoryKb: number | null;
  }[];
};

export class JudgeUnavailableError extends Error {}

/**
 * Talks to the self-hosted judge service (judge/server.mjs). User code is never
 * executed in this process.
 */
export async function executeOnJudge(req: {
  language: JudgeLanguage;
  source: string;
  tests: { id: number; input: string }[];
  timeLimitMs: number;
  memoryLimitMb: number;
}): Promise<JudgeResponse> {
  const base = process.env.JUDGE_URL;
  if (!base) throw new JudgeUnavailableError("JUDGE_URL is not configured");
  let res: Response;
  try {
    res = await fetch(`${base.replace(/\/$/, "")}/execute`, {
      method: "POST",
      headers: { "content-type": "application/json", "x-judge-token": process.env.JUDGE_API_TOKEN ?? "" },
      body: JSON.stringify(req),
      signal: AbortSignal.timeout(180_000),
    });
  } catch (err) {
    throw new JudgeUnavailableError(`Judge service unreachable: ${(err as Error).message}`);
  }
  const data = await res.json().catch(() => null);
  if (res.status === 429) throw new JudgeUnavailableError("The judge is busy. Try again in a few seconds.");
  if (!res.ok || !data) throw new JudgeUnavailableError(`Judge error (${res.status}): ${data?.error ?? "unknown"}`);
  return data as JudgeResponse;
}

export async function judgeHealth() {
  const base = process.env.JUDGE_URL;
  if (!base) return { ok: false, error: "JUDGE_URL is not configured" };
  try {
    const res = await fetch(`${base.replace(/\/$/, "")}/health`, { signal: AbortSignal.timeout(3000) });
    return { ok: res.ok, ...(await res.json()) };
  } catch (err) {
    return { ok: false, error: (err as Error).message };
  }
}
