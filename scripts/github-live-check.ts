/**
 * Live end-to-end check of the GitHub sync layer against the REAL GitHub API.
 * Creates a private throwaway repository, syncs a sample solution with the same
 * code CodeForge uses (lib/github/*), verifies the result through the API, then
 * tries to delete the repository.
 *
 *   GITHUB_TEST_TOKEN=<token with repo scope> npx tsx scripts/github-live-check.ts
 *
 * (Uses a personal token directly; the OAuth redirect itself needs a registered OAuth App.)
 */
import { createRepo, commitFiles, deleteRepoIfAllowed } from "../lib/github/commit";
import { gh, GithubError } from "../lib/github/api";
import { problemReadme, rootReadme, solutionPath, type SyncProblem } from "../lib/github/files";

const token = process.env.GITHUB_TEST_TOKEN;
if (!token) throw new Error("set GITHUB_TEST_TOKEN");

const problem: SyncProblem = {
  slug: "two-sum", title: "Two Sum", difficulty: "EASY", source: "CURATED", mode: "FUNCTION",
  topic: { slug: "arrays-hashing", name: "Arrays & Hashing" }, externalUrl: "https://leetcode.com/problems/two-sum/",
  difficultyEstimated: false, contest: null,
};
const contestProblem: SyncProblem = {
  slug: "balanced-teams", title: "Balanced Teams", difficulty: "MEDIUM", source: "CUSTOM", mode: "STDIN_STDOUT", topic: null,
  externalUrl: null, difficultyEstimated: true, contest: { slug: "iupc-2025", title: "IUPC 2025", university: "Test University", year: 2025 },
};

const check = (cond: boolean, what: string) => {
  console.log(`${cond ? "PASS" : "FAIL"}  ${what}`);
  if (!cond) process.exitCode = 1;
};

async function tree(owner: string, name: string) {
  const t = await gh<{ tree: { path: string; type: string }[] }>(token!, `/repos/${owner}/${name}/git/trees/HEAD?recursive=1`);
  return t.tree.filter((e) => e.type === "blob").map((e) => e.path).sort();
}
async function file(owner: string, name: string, path: string) {
  const r = await gh<{ content: string }>(token!, `/repos/${owner}/${name}/contents/${path}`);
  return Buffer.from(r.content, "base64").toString("utf8");
}
const commitCount = async (owner: string, name: string) => (await gh<unknown[]>(token!, `/repos/${owner}/${name}/commits?per_page=100`)).length;

async function main() {
  const me = await gh<{ login: string }>(token!, "/user");
  const repoName = `codeforge-sync-test-${Date.now().toString(36)}`;
  const repo = await createRepo(token!, repoName, true, "Throwaway repo for CodeForge sync verification");
  const ref = { owner: repo.owner.login, name: repo.name, branch: repo.default_branch };
  console.log(`created private repo ${repo.full_name}`);
  check(repo.private === true, "repository is private by default");
  try {
    // 1. First sync: two languages for one problem + a contest problem, one commit.
    const py1 = "class Solution:\n    def twoSum(self, nums, target):\n        return [0, 1]\n";
    const files1 = [
      { path: solutionPath(problem, "PYTHON"), content: py1 },
      { path: `${"arrays-hashing/two-sum"}/README.md`, content: problemReadme(problem, [{ language: "PYTHON", code: py1, timeMs: 85, memoryKb: 36000, acceptedAt: new Date() }]) },
      { path: solutionPath(contestProblem, "JAVA"), content: "public class Main { public static void main(String[] a) {} }\n" },
      { path: "README.md", content: rootReadme(me.login, [{ problem, languages: ["PYTHON"] }, { problem: contestProblem, languages: ["JAVA"] }]) },
    ];
    const before = await commitCount(ref.owner, ref.name);
    const r1 = await commitFiles(token!, ref, files1, "Sync 2 solutions from CodeForge");
    const paths1 = await tree(ref.owner, ref.name);
    check(r1.changed && Boolean(r1.commitSha), "first sync created a commit");
    check((await commitCount(ref.owner, ref.name)) - before === 1, "all files went into exactly one commit");
    check(paths1.includes("arrays-hashing/two-sum/solution.py"), "python solution at <topic>/<problem>/solution.py");
    check(paths1.includes("contests/iupc-2025/balanced-teams/Main.java"), "contest problem under contests/<contest>/<problem>/");
    check(paths1.includes("arrays-hashing/two-sum/README.md") && paths1.includes("README.md"), "problem README and root README generated");
    check((await file(ref.owner, ref.name, "arrays-hashing/two-sum/solution.py")) === py1, "solution content stored byte-for-byte");
    check((await file(ref.owner, ref.name, "README.md")).includes("2 accepted problems"), "root README lists the synced problems");

    // 2. Re-sync with a changed solution + a second language: existing file updated in place.
    const py2 = "class Solution:\n    def twoSum(self, nums, target):\n        seen = {}\n        return []\n";
    const before2 = await commitCount(ref.owner, ref.name);
    const r2 = await commitFiles(token!, ref, [
      { path: solutionPath(problem, "PYTHON"), content: py2 },
      { path: solutionPath(problem, "CPP"), content: "class Solution {};\n" },
    ], "Update Two Sum");
    const paths2 = await tree(ref.owner, ref.name);
    check(r2.changed, "changed solution produced a new commit");
    check((await commitCount(ref.owner, ref.name)) - before2 === 1, "update is one commit");
    check((await file(ref.owner, ref.name, "arrays-hashing/two-sum/solution.py")) === py2, "existing solution.py updated in place");
    check(paths2.length === paths1.length + 1 && paths2.filter((p) => p.endsWith("solution.py")).length === 1, "no duplicate files (only the new C++ file was added)");

    // 3. Re-sync with identical content: no commit.
    const before3 = await commitCount(ref.owner, ref.name);
    const r3 = await commitFiles(token!, ref, [{ path: solutionPath(problem, "PYTHON"), content: py2 }], "No-op");
    check(!r3.changed && r3.commitSha === null, "identical re-sync reports unchanged");
    check((await commitCount(ref.owner, ref.name)) === before3, "identical re-sync made no commit");

    // 4. Bad token is reported as an auth error.
    const bad = await gh("gho_definitely_invalid", "/user").catch((e) => e);
    check(bad instanceof GithubError && bad.kind === "auth", "an invalid token maps to an 'auth / reconnect' error");
  } finally {
    try {
      await deleteRepoIfAllowed(token!, ref.owner, ref.name);
      console.log(`deleted ${repo.full_name}`);
    } catch (err) {
      console.log(`COULD NOT DELETE ${repo.full_name}: ${(err as Error).message}`);
      console.log(`  -> delete it at https://github.com/${repo.full_name}/settings (Danger Zone), or run: gh auth refresh -s delete_repo && gh repo delete ${repo.full_name} --yes`);
    }
  }
}
main().catch((e) => {
  console.error("live check crashed:", e instanceof Error ? e.message : e);
  process.exit(1);
});
