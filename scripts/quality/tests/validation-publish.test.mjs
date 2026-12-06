import assert from "node:assert/strict";
import test from "node:test";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fixture, git, success } from "./publication-fixture.mjs";

test("npm entry point pushes the validated branch and fast-forwards the primary", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const candidate = git(pbi, "rev-parse", "HEAD");
  const output = await success(f.start(pbi, { npm: true }));
  assert.match(output, /validationMs=\d+/);
  assert.match(output, /lockWaitMs=\d+/);
  assert.match(output, /lockHeldMs=\d+/);
  assert.equal(f.tip(), candidate);
  assert.equal(git(f.primary, "rev-parse", "main"), candidate);
  assert.equal(git(f.primary, "rev-parse", "origin/main"), candidate);
  assert.equal(git(f.primary, "status", "--porcelain"), "");
  assert.equal(git(pbi, "branch", "--show-current"), "pbi");
});

test("the Unix publisher handles a long temporary directory", { skip: process.platform === "win32" }, async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const temporary = join(f.root, "t".repeat(110));
  mkdirSync(temporary);
  await success(f.start(pbi, { temporary }));
  assert.equal(f.tip(), git(pbi, "rev-parse", "HEAD"));
});

test("dirty primary and divergent main block publication", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const base = f.tip();
  writeFileSync(join(f.primary, "README.md"), "User changes\n");
  assert.notEqual((await f.start(pbi).done).code, 0);
  assert.equal(f.tip(), base);
  git(f.primary, "add", "README.md");
  git(f.primary, "commit", "-m", "Local main divergence");
  const divergent = git(f.primary, "rev-parse", "HEAD");
  assert.notEqual((await f.start(pbi).done).code, 0);
  assert.equal(git(f.primary, "rev-parse", "HEAD"), divergent);
  assert.equal(f.tip(), base);
});

test("a rejecting native pre-push blocks publication and releases the worktree for retry", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const base = f.tip();
  f.mark("pbi.reject");
  assert.notEqual((await f.start(pbi).done).code, 0);
  assert.equal(f.tip(), base);
  assert.equal(git(f.primary, "rev-parse", "HEAD"), base);
  f.unmark("pbi.reject");
  await success(f.start(pbi));
});

test("a missing active native hook refuses without a push", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const base = f.tip();
  git(f.primary, "config", "core.hooksPath", ".missing-hooks");
  const refused = await f.start(pbi).done;
  assert.notEqual(refused.code, 0);
  assert.match(refused.output, /hook Git actif/);
  assert.equal(f.tip(), base);
});

test("withdrawn Prepare mode refuses before publishing", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const before = f.tip();
  assert.notEqual((await f.start(pbi, { extra: ["-Prepare"] }).done).code, 0);
  assert.equal(f.tip(), before);
  assert.equal(git(f.root, "--git-dir=remote.git", "for-each-ref", "--format=%(refname)"), "refs/heads/main");
});
