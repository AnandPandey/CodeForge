import { GithubError, gh, type GithubRepo } from "./api";

export type RepoRef = { owner: string; name: string; branch: string };
export type FileChange = { path: string; content: string };

const enc = (s: string) => encodeURIComponent(s);
const repoPath = (r: RepoRef) => `/repos/${enc(r.owner)}/${enc(r.name)}`;

export const getRepo = (token: string, owner: string, name: string) => gh<GithubRepo>(token, `/repos/${enc(owner)}/${enc(name)}`);

export async function createRepo(token: string, name: string, isPrivate: boolean, description: string) {
  return gh<GithubRepo>(token, "/user/repos", { method: "POST", body: { name, private: isPrivate, description, auto_init: true } });
}

export async function listWritableRepos(token: string) {
  const repos = await gh<GithubRepo[]>(token, "/user/repos?affiliation=owner&sort=pushed&per_page=100");
  return repos.filter((r) => r.permissions?.push).map((r) => ({ fullName: r.full_name, owner: r.owner.login, name: r.name, private: r.private, defaultBranch: r.default_branch }));
}

/** An empty repository has no branch to commit onto: create the first commit with a README. */
async function ensureBranch(token: string, repo: RepoRef) {
  try {
    await gh(token, `${repoPath(repo)}/git/ref/heads/${repo.branch}`);
  } catch (err) {
    if (!(err instanceof GithubError) || (err.status !== 404 && err.status !== 409)) throw err;
    await gh(token, `${repoPath(repo)}/contents/README.md`, {
      method: "PUT",
      body: { message: "Initialize repository", content: Buffer.from("# Solutions\n").toString("base64"), branch: repo.branch },
    });
  }
}

/**
 * Writes all `files` in ONE commit using the Git Data API (blobs → tree → commit → ref).
 * Tree entries are keyed by path, so existing files are updated in place and
 * nothing is ever duplicated. If the resulting tree equals the current one
 * (nothing changed) no commit is made and `commitSha` is null.
 */
export async function commitFiles(token: string, repo: RepoRef, files: FileChange[], message: string, attempt = 0): Promise<{ commitSha: string | null; changed: boolean }> {
  await ensureBranch(token, repo);
  const base = repoPath(repo);
  const ref = await gh<{ object: { sha: string } }>(token, `${base}/git/ref/heads/${repo.branch}`);
  const headSha = ref.object.sha;
  const head = await gh<{ tree: { sha: string } }>(token, `${base}/git/commits/${headSha}`);
  const tree = await gh<{ sha: string }>(token, `${base}/git/trees`, {
    method: "POST",
    body: { base_tree: head.tree.sha, tree: files.map((f) => ({ path: f.path, mode: "100644", type: "blob", content: f.content })) },
  });
  if (tree.sha === head.tree.sha) return { commitSha: null, changed: false };
  const commit = await gh<{ sha: string }>(token, `${base}/git/commits`, { method: "POST", body: { message, tree: tree.sha, parents: [headSha] } });
  try {
    await gh(token, `${base}/git/refs/heads/${repo.branch}`, { method: "PATCH", body: { sha: commit.sha, force: false } });
  } catch (err) {
    // Someone pushed in between: rebuild on the new head once.
    if (err instanceof GithubError && err.kind === "validation" && attempt < 2) return commitFiles(token, repo, files, message, attempt + 1);
    throw err;
  }
  return { commitSha: commit.sha, changed: true };
}

export async function deleteRepoIfAllowed(token: string, owner: string, name: string) {
  await gh(token, `${repoPath({ owner, name, branch: "" })}`, { method: "DELETE" });
}
