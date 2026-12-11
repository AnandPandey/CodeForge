// CodeForge Judge — a small, self-hosted code execution service.
//
// Runs inside its own Docker container (see judge/Dockerfile and docker-compose.yml).
// Every job is compiled and executed as an unprivileged per-slot Linux user with
// rlimits (CPU, address space, processes, file size, open files), a wall-clock
// timeout, an output cap, a private 0700 working directory, a scrubbed
// environment and no outbound network (iptables owner match, see entrypoint.sh).
//
// This service never sees expected outputs: it only executes code and reports
// what happened. Verdicts are decided by the web application.

import http from "node:http";
import { spawn } from "node:child_process";
import { mkdir, writeFile, readFile, rm, chown, chmod, open } from "node:fs/promises";
import { randomUUID, timingSafeEqual } from "node:crypto";
import path from "node:path";

const PORT = Number(process.env.JUDGE_PORT || 2358);
const TOKEN = process.env.JUDGE_API_TOKEN || "";
if (process.env.JUDGE_PRODUCTION === "1" && (TOKEN.length < 16 || TOKEN === "dev-judge-token-change-me")) {
  console.error("[judge] refusing to start: JUDGE_PRODUCTION=1 requires a random JUDGE_API_TOKEN of at least 16 characters (not the development default).");
  process.exit(1);
}
const SLOTS = Math.max(1, Math.min(8, Number(process.env.JUDGE_CONCURRENCY || 2)));
const MAX_QUEUE = Number(process.env.JUDGE_MAX_QUEUE || 32);
const SANDBOX_ROOT = process.env.JUDGE_SANDBOX_DIR || "/sandbox";
const BASE_UID = 1500; // runner0..runner7 are created in the Dockerfile

const MAX_SOURCE_BYTES = 128 * 1024;
const MAX_INPUT_BYTES = 8 * 1024 * 1024;
const MAX_TESTS = 100;
const MAX_OUTPUT_BYTES = 4 * 1024 * 1024; // per test, stdout
const MAX_STDERR_BYTES = 16 * 1024;
const COMPILE_TIMEOUT_MS = 20000;

const LANGUAGES = {
  python: {
    file: "main.py",
    compile: null,
    run: () => ["python3", "-B", "-S", "main.py"],
    limitAddressSpace: true,
    timeFactor: 1.5,
  },
  cpp: {
    file: "main.cpp",
    compile: () => ["g++", "-std=c++17", "-O2", "-pipe", "-o", "main", "main.cpp"],
    run: () => ["./main"],
    limitAddressSpace: true,
    timeFactor: 1,
  },
  java: {
    file: "Main.java",
    compile: () => ["javac", "-J-Xmx384m", "-J-XX:+UseSerialGC", "-J-XX:-UsePerfData", "-encoding", "UTF-8", "Main.java"],
    run: (memMb) => ["java", `-Xmx${memMb}m`, "-Xss64m", "-XX:+UseSerialGC", "-XX:-UsePerfData", "-cp", ".", "Main"],
    // The JVM reserves a lot of virtual memory; we bound the heap with -Xmx instead.
    limitAddressSpace: false,
    timeFactor: 2,
    timeBonusMs: 500,
  },
  javascript: {
    file: "main.js",
    compile: null,
    run: (memMb) => ["node", `--max-old-space-size=${memMb}`, "--stack-size=65500", "main.js"],
    // V8 also reserves a large virtual range; heap is bounded by --max-old-space-size.
    limitAddressSpace: false,
    timeFactor: 1.5,
  },
};

// ---------------------------------------------------------------------------
// Concurrency: a fixed pool of slots, each with its own Linux user.
// ---------------------------------------------------------------------------
const freeSlots = Array.from({ length: SLOTS }, (_, i) => i);
const waiters = [];

function acquireSlot() {
  if (freeSlots.length > 0) return Promise.resolve(freeSlots.shift());
  if (waiters.length >= MAX_QUEUE) return Promise.reject(new HttpError(429, "Judge queue is full, try again shortly"));
  return new Promise((resolve) => waiters.push(resolve));
}

function releaseSlot(slot) {
  const next = waiters.shift();
  if (next) next(slot);
  else freeSlots.push(slot);
}

class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

// ---------------------------------------------------------------------------
// Process execution with limits
// ---------------------------------------------------------------------------
function runLimited({ cmd, cwd, uid, stdinPath, timeLimitMs, cpuSeconds, addressSpaceBytes, timeFile }) {
  return new Promise(async (resolve) => {
    const prlimitArgs = [
      `--cpu=${cpuSeconds}`,
      "--nproc=128",
      "--nofile=64",
      `--fsize=${16 * 1024 * 1024}`,
      "--core=0",
    ];
    if (addressSpaceBytes) prlimitArgs.push(`--as=${addressSpaceBytes}`);

    const args = [...prlimitArgs, "--", "/usr/bin/time", "-f", "%M %e", "-o", timeFile, ...cmd];

    let stdinFd = "ignore";
    let stdinHandle = null;
    if (stdinPath) {
      stdinHandle = await open(stdinPath, "r");
      stdinFd = stdinHandle.fd;
    }

    const started = process.hrtime.bigint();
    const child = spawn("prlimit", args, {
      cwd,
      uid,
      gid: uid,
      detached: true,
      stdio: [stdinFd, "pipe", "pipe"],
      env: {
        PATH: "/usr/local/bin:/usr/bin:/bin",
        HOME: cwd,
        TMPDIR: cwd,
        LANG: "C.UTF-8",
        PYTHONIOENCODING: "utf-8",
      },
    });

    let stdout = Buffer.alloc(0);
    let stderr = Buffer.alloc(0);
    let outputExceeded = false;
    let timedOut = false;

    child.stdout.on("data", (chunk) => {
      if (stdout.length + chunk.length > MAX_OUTPUT_BYTES) {
        outputExceeded = true;
        killGroup(child.pid);
        return;
      }
      stdout = Buffer.concat([stdout, chunk]);
    });
    child.stderr.on("data", (chunk) => {
      if (stderr.length < MAX_STDERR_BYTES) stderr = Buffer.concat([stderr, chunk]).subarray(0, MAX_STDERR_BYTES);
    });

    const timer = setTimeout(() => {
      timedOut = true;
      killGroup(child.pid);
    }, timeLimitMs);

    child.on("error", (err) => {
      clearTimeout(timer);
      stdinHandle?.close().catch(() => {});
      resolve({ exitCode: -1, signal: null, stdout: "", stderr: String(err), wallMs: 0, memoryKb: null, timedOut: false, outputExceeded: false });
    });

    child.on("close", async (exitCode, signal) => {
      clearTimeout(timer);
      stdinHandle?.close().catch(() => {});
      const wallMs = Number(process.hrtime.bigint() - started) / 1e6;
      let memoryKb = null;
      let innerExit = exitCode;
      try {
        const raw = await readFile(timeFile, "utf8");
        // GNU time writes "Command terminated by signal N" / "Command exited with non-zero status N" lines first
        const lines = raw.trim().split("\n");
        const last = lines[lines.length - 1].trim().split(/\s+/);
        memoryKb = Number(last[0]) || null;
        const sig = raw.match(/terminated by signal (\d+)/);
        if (sig) signal = signal || `SIG${sig[1]}`;
      } catch {
        // time file missing: process was killed before /usr/bin/time could write it
      }
      resolve({
        exitCode: innerExit,
        signal,
        stdout: stdout.toString("utf8"),
        stderr: stderr.toString("utf8"),
        wallMs: Math.round(wallMs),
        memoryKb,
        timedOut,
        outputExceeded,
      });
    });
  });
}

function killGroup(pid) {
  try {
    process.kill(-pid, "SIGKILL");
  } catch {
    /* already gone */
  }
}

function killUser(uid) {
  return new Promise((resolve) => {
    const p = spawn("pkill", ["-9", "-U", String(uid)], { stdio: "ignore" });
    p.on("close", () => resolve());
    p.on("error", () => resolve());
  });
}

const MEMORY_ERROR_PATTERNS = [
  /MemoryError/,
  /std::bad_alloc/,
  /OutOfMemoryError/,
  /JavaScript heap out of memory/,
  /Cannot allocate memory/,
];

function classify(run, memoryLimitMb, timeLimitMs) {
  if (run.timedOut) return "TIME_LIMIT_EXCEEDED";
  if (run.signal === "SIGXCPU" || run.signal === "SIG24") return "TIME_LIMIT_EXCEEDED";
  if (run.outputExceeded) return "OUTPUT_LIMIT_EXCEEDED";
  if (run.memoryKb && run.memoryKb > memoryLimitMb * 1024) return "MEMORY_LIMIT_EXCEEDED";
  if (run.exitCode !== 0 || run.signal) {
    if (MEMORY_ERROR_PATTERNS.some((re) => re.test(run.stderr))) return "MEMORY_LIMIT_EXCEEDED";
    return "RUNTIME_ERROR";
  }
  if (run.wallMs > timeLimitMs) return "TIME_LIMIT_EXCEEDED";
  return "OK";
}

// ---------------------------------------------------------------------------
// Job
// ---------------------------------------------------------------------------
async function executeJob(body) {
  const { language, source } = body;
  const lang = LANGUAGES[language];
  if (!lang) throw new HttpError(400, `Unsupported language: ${language}`);
  if (typeof source !== "string" || source.length === 0) throw new HttpError(400, "source is required");
  if (Buffer.byteLength(source) > MAX_SOURCE_BYTES) throw new HttpError(413, "source is too large");
  const tests = Array.isArray(body.tests) ? body.tests : [];
  if (tests.length === 0) throw new HttpError(400, "at least one test is required");
  if (tests.length > MAX_TESTS) throw new HttpError(400, `at most ${MAX_TESTS} tests per job`);
  let totalInput = 0;
  for (const t of tests) {
    if (typeof t.input !== "string") throw new HttpError(400, "each test needs a string input");
    totalInput += Buffer.byteLength(t.input);
  }
  if (totalInput > MAX_INPUT_BYTES) throw new HttpError(413, "test input is too large");

  const timeLimitMs = clamp(Number(body.timeLimitMs) || 2000, 100, 15000);
  const memoryLimitMb = clamp(Number(body.memoryLimitMb) || 256, 32, 1024);
  const effectiveTimeMs = Math.round(timeLimitMs * lang.timeFactor + (lang.timeBonusMs || 0));
  const stopOnFirstFailure = Boolean(body.stopOnFirstFailure);

  const slot = await acquireSlot();
  const uid = BASE_UID + slot;
  const jobDir = path.join(SANDBOX_ROOT, `job-${randomUUID()}`);
  try {
    await mkdir(jobDir, { recursive: false, mode: 0o700 });
    await writeFile(path.join(jobDir, lang.file), source, { mode: 0o600 });
    await chown(jobDir, uid, uid);
    await chown(path.join(jobDir, lang.file), uid, uid);

    // Compile
    if (lang.compile) {
      const c = await runLimited({
        cmd: lang.compile(),
        cwd: jobDir,
        uid,
        stdinPath: null,
        timeLimitMs: COMPILE_TIMEOUT_MS,
        cpuSeconds: Math.ceil(COMPILE_TIMEOUT_MS / 1000),
        addressSpaceBytes: null,
        timeFile: path.join(jobDir, ".compile-time"),
      });
      await killUser(uid);
      if (c.exitCode !== 0 || c.timedOut) {
        const output = (c.stderr || c.stdout || "").replaceAll(jobDir + "/", "");
        return {
          compile: { ok: false, output: c.timedOut ? "Compilation timed out" : output.slice(0, 8000) },
          results: [],
        };
      }
    }

    const results = [];
    for (let i = 0; i < tests.length; i++) {
      const t = tests[i];
      const inputPath = path.join(jobDir, `.in-${i}`);
      await writeFile(inputPath, t.input, { mode: 0o644 });
      const r = await runLimited({
        cmd: lang.run(memoryLimitMb),
        cwd: jobDir,
        uid,
        stdinPath: inputPath,
        timeLimitMs: effectiveTimeMs + 1000, // wall clock gets a grace second; CPU limit is primary
        cpuSeconds: Math.ceil(effectiveTimeMs / 1000) + 1,
        addressSpaceBytes: lang.limitAddressSpace ? (memoryLimitMb + 64) * 1024 * 1024 : null,
        timeFile: path.join(jobDir, `.time-${i}`),
      });
      await killUser(uid);
      const status = classify(r, memoryLimitMb, effectiveTimeMs);
      results.push({
        id: t.id ?? i,
        status,
        stdout: r.stdout,
        stderr: r.stderr.replaceAll(jobDir + "/", ""),
        exitCode: r.exitCode,
        timeMs: r.wallMs,
        memoryKb: r.memoryKb,
      });
      await rm(inputPath, { force: true }).catch(() => {});
      if (stopOnFirstFailure && status !== "OK") break;
    }
    return { compile: { ok: true, output: "" }, results, effectiveTimeLimitMs: effectiveTimeMs };
  } finally {
    await killUser(uid);
    await rm(jobDir, { recursive: true, force: true }).catch(() => {});
    releaseSlot(slot);
  }
}

function clamp(n, lo, hi) {
  return Math.min(hi, Math.max(lo, n));
}

// ---------------------------------------------------------------------------
// HTTP
// ---------------------------------------------------------------------------
function authorized(req) {
  if (!TOKEN) return true; // local development without a token
  const given = Buffer.from(String(req.headers["x-judge-token"] || ""));
  const expected = Buffer.from(TOKEN);
  return given.length === expected.length && timingSafeEqual(given, expected);
}

function send(res, status, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(status, { "content-type": "application/json", "content-length": Buffer.byteLength(body) });
  res.end(body);
}

async function readBody(req) {
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > MAX_INPUT_BYTES + MAX_SOURCE_BYTES + 64 * 1024) throw new HttpError(413, "request too large");
    chunks.push(chunk);
  }
  try {
    return JSON.parse(Buffer.concat(chunks).toString("utf8"));
  } catch {
    throw new HttpError(400, "invalid JSON");
  }
}

const server = http.createServer(async (req, res) => {
  try {
    if (req.method === "GET" && req.url === "/health") {
      return send(res, 200, { ok: true, slots: SLOTS, free: freeSlots.length, queued: waiters.length });
    }
    if (!authorized(req)) return send(res, 401, { error: "unauthorized" });
    if (req.method === "GET" && req.url === "/languages") {
      return send(res, 200, { languages: Object.keys(LANGUAGES) });
    }
    if (req.method === "POST" && req.url === "/execute") {
      const body = await readBody(req);
      const result = await executeJob(body);
      return send(res, 200, result);
    }
    send(res, 404, { error: "not found" });
  } catch (err) {
    const status = err instanceof HttpError ? err.status : 500;
    if (status === 500) console.error(err);
    send(res, status, { error: status === 500 ? "internal judge error" : err.message });
  }
});

await mkdir(SANDBOX_ROOT, { recursive: true });
await chmod(SANDBOX_ROOT, 0o711);
server.listen(PORT, () => {
  console.log(`[judge] listening on :${PORT} with ${SLOTS} slot(s)${TOKEN ? "" : " (WARNING: no JUDGE_API_TOKEN set)"}`);
});
