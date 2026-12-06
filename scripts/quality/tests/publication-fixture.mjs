import assert from "node:assert/strict";
import { execFileSync, spawn } from "node:child_process";
import {
  chmodSync, copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync,
  rmSync, writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { setTimeout } from "node:timers/promises";
import { fileURLToPath } from "node:url";

const source = fileURLToPath(new URL("../../../", import.meta.url));
const env = Object.fromEntries(
  Object.entries(process.env).filter(([name]) => !name.startsWith("GIT_")),
);
export const git = (cwd, ...args) =>
  execFileSync("git", ["-C", cwd, ...args], {
    encoding: "utf8", env, stdio: ["ignore", "pipe", "pipe"],
  }).trim();

export async function until(check, description) {
  const deadline = Date.now() + 25000;
  do {
    const result = check();
    if (result) return result;
    await setTimeout(25);
  } while (Date.now() < deadline);
  assert.fail(description);
}

const gate = [
  "import { existsSync, readFileSync, writeFileSync } from 'node:fs';",
  "import { setTimeout } from 'node:timers/promises';",
  "import { waitForPublication } from './publish-hook.mjs';",
  "const started = performance.now();",
  "const args = process.argv.slice(2);",
  "const update = readFileSync(0, 'utf8').trim().split(/\\s+/);",
  "const branch = update[0].split('/').at(-1);",
  "const path = process.env.TEST_PUBLICATION_CONTROL + '/' + branch;",
  "writeFileSync(path + '.ready', update[1]);",
  "while (existsSync(path + '.hold') && !existsSync(path + '.release')) await setTimeout(10);",
  "writeFileSync(path + '.done', update[1]);",
  "writeFileSync(path + '.duration', String(Math.round(performance.now() - started)));",
  "if (existsSync(path + '.reject')) process.exit(1);",
  "if (args.includes('--publish-pipe'))",
  "  process.exitCode = waitForPublication(args.at(-1), performance.now() - started);",
].join("\n");

const files = [
  ".githooks/pre-push",
  "scripts/publish.ps1",
  "scripts/publish-git.ps1",
  "scripts/run-powershell.mjs",
  "scripts/quality/check-contribution-workflow.ps1",
  "scripts/quality/changes.mjs",
  "scripts/quality/main-protection.mjs",
  "scripts/quality/publish-hook.mjs",
  "scripts/quality/wait-ci.mjs",
];

export function fixture({ legacy } = {}) {
  const root = mkdtempSync(join(tmpdir(), "assess-publish-test-"));
  const primary = join(root, "primary");
  const remote = join(root, "remote.git");
  mkdirSync(primary);
  git(root, "init", "--bare", "--initial-branch=main", remote);
  git(primary, "init", "-b", "main");
  git(primary, "config", "user.email", "test@example.invalid");
  git(primary, "config", "user.name", "Validation test");
  git(primary, "config", "core.autocrlf", "false");
  writeFileSync(join(primary, "README.md"), "Initial\n");
  for (const name of files) {
    const target = join(primary, name);
    mkdirSync(dirname(target), { recursive: true });
    copyFileSync(join(source, name), target);
  }
  if (legacy) writeFileSync(join(primary, "scripts/publish.ps1"), legacy);
  chmodSync(join(primary, ".githooks/pre-push"), 0o755);
  writeFileSync(join(primary, "scripts/quality/selective.mjs"), gate);
  git(primary, "add", ".");
  git(primary, "update-index", "--chmod=+x", ".githooks/pre-push");
  git(primary, "commit", "-m", "Initial");
  git(primary, "remote", "add", "origin", remote);
  git(primary, "push", "origin", "main");
  git(primary, "config", "core.hooksPath", ".githooks");
  const branch = (name) => {
    const worktree = join(root, name);
    git(primary, "worktree", "add", "-b", name, worktree);
    writeFileSync(join(worktree, name + ".txt"), name + "\n");
    git(worktree, "add", ".");
    git(worktree, "commit", "-m", name);
    return worktree;
  };
  const children = new Set();
  const processes = [];
  const start = (worktree, { npm = false, extra = [], script = "scripts/publish.ps1", temporary } = {}) => {
    const powershell = process.platform === "win32" ? "powershell.exe" : "pwsh";
    const policy = process.platform === "win32" ? ["-ExecutionPolicy", "Bypass"] : [];
    const child = spawn(npm ? process.execPath : powershell, npm
      ? ["scripts/run-powershell.mjs", script, ...extra]
      : ["-NoProfile", ...policy, "-File", script, ...extra], {
      cwd: worktree,
      env: {
        ...env,
        TEST_PUBLICATION_CONTROL: root,
        ...(temporary && { TMPDIR: temporary }),
      },
      stdio: ["ignore", "pipe", "pipe"],
    });
    children.add(child);
    let output = "";
    for (const stream of [child.stdout, child.stderr])
      stream.on("data", (chunk) => { output += chunk; });
    const done = new Promise((ok, fail) => {
      child.on("error", fail);
      child.on("close", (code) => { children.delete(child); ok({ code, output }); });
    });
    processes.push(done);
    return { child, done, output: () => output };
  };
  const marker = (name) => join(root, name);
  const journal = (worktree) =>
    join(git(worktree, "rev-parse", "--absolute-git-dir"), "assess-publish-pending.json");
  return {
    root, primary, remote, branch, start, journal,
    mark: (name, value = "") => writeFileSync(marker(name), value),
    unmark: (name) => rmSync(marker(name), { force: true }),
    marked: (name) => existsSync(marker(name)),
    read: (name) => readFileSync(marker(name), "utf8"),
    tip: () => git(root, "--git-dir=remote.git", "rev-parse", "refs/heads/main"),
    async cleanup() {
      for (const child of children) child.kill();
      const stopped = AbortSignal.timeout(5000);
      await Promise.race([Promise.allSettled(processes), setTimeout(5000, null, {
        signal: stopped,
      }).catch(() => null)]);
      rmSync(root, { recursive: true, force: true, maxRetries: 10, retryDelay: 100 });
    },
  };
}

export function externalClone(f) {
  const path = join(f.root, "external");
  git(f.root, "clone", f.remote, path);
  git(path, "config", "user.email", "external@example.invalid");
  git(path, "config", "user.name", "External");
  writeFileSync(join(path, "external.txt"), "outside\n");
  git(path, "add", ".");
  git(path, "commit", "-m", "External");
  return path;
}

export function serverBarrier(f, hook, candidate) {
  const path = resolve(f.remote, "hooks", hook);
  const root = f.root.replaceAll("\\", "/").replaceAll("'", "'\\''");
  writeFileSync(path, [
    "#!/bin/sh",
    "read old new ref",
    '[ "$new" = "' + candidate + '" ] || exit 0',
    "root='" + root + "'",
    'touch "$root/server.ready"',
    'while [ ! -f "$root/server.release" ]; do sleep .025; done',
    'touch "$root/server.done"',
    "",
  ].join("\n"));
  chmodSync(path, 0o755);
}

export function gateReady(f, branch, task) {
  return until(() => {
    assert.equal(task.child.exitCode, null, task.output());
    return f.marked(branch + ".ready");
  }, "Le hook ne s'est pas presente");
}

export async function success(task) {
  const result = await task.done;
  assert.equal(result.code, 0, result.output);
  return result.output;
}
