import assert from "node:assert/strict";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout } from "node:timers/promises";
import { fileURLToPath } from "node:url";
import test from "node:test";
import {
  externalClone, fixture, gateReady, git, serverBarrier, success, until,
} from "./publication-fixture.mjs";

const metrics = (output) => Object.fromEntries(
  [...output.matchAll(/(validationMs|lockWaitMs|lockHeldMs)=(\d+)/g)]
    .map(([, key, value]) => [key, Number(value)]),
);

test("the short worktree publishes while the long native hook is blocked", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const long = f.branch("long");
  const short = f.branch("short");
  const shortSha = git(short, "rev-parse", "HEAD");
  const longOriginal = git(long, "rev-parse", "HEAD");
  f.mark("long.hold");
  const first = f.start(long);
  await gateReady(f, "long", first);
  const start = performance.now();
  const shortOutput = await success(f.start(short));
  assert.equal(f.tip(), shortSha);
  assert.equal(git(f.primary, "rev-parse", "HEAD"), shortSha);
  assert.equal(f.marked("long.done"), false);
  assert.equal(first.child.exitCode, null);
  const shortWallMs = Math.round(performance.now() - start);
  f.mark("long.release");
  const longOutput = await success(first);
  const rebased = git(long, "rev-parse", "HEAD");
  assert.notEqual(rebased, longOriginal);
  assert.equal(git(long, "rev-parse", "HEAD^"), shortSha);
  assert.equal(f.read("long.done"), rebased);
  assert.equal(f.tip(), rebased);
  assert.equal(git(f.primary, "rev-parse", "HEAD"), rebased);
  t.diagnostic(JSON.stringify({ short: metrics(shortOutput), long: metrics(longOutput),
    shortWallMs }));
});

test("a principal dirtied during validation is preserved and the integration lock is released", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const long = f.branch("long");
  const base = f.tip();
  f.mark("long.hold");
  const running = f.start(long);
  await gateReady(f, "long", running);
  const file = join(f.primary, "README.md");
  writeFileSync(file, "user edit\n");
  f.mark("long.release");
  const refused = await running.done;
  assert.notEqual(refused.code, 0);
  assert.match(refused.output, /Checkout sale/);
  assert.match(refused.output, /lockHeldMs=/);
  assert.equal(readFileSync(file, "utf8"), "user edit\n");
  assert.equal(f.tip(), base);
  git(f.primary, "restore", "README.md");
  await success(f.start(long));
});

test("Git rejects an external update after admission and the candidate is revalidated", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const original = git(pbi, "rev-parse", "HEAD");
  const external = externalClone(f);
  serverBarrier(f, "pre-receive", original);
  const running = f.start(pbi);
  try {
    await until(() => f.marked("server.ready"), "Git did not reach receive-pack");
    git(external, "push", "origin", "main");
  } finally {
    f.mark("server.release");
  }
  await success(running);
  assert.notEqual(f.tip(), original);
  assert.equal(git(pbi, "rev-parse", "HEAD^"), git(external, "rev-parse", "HEAD"));
  assert.equal(f.read("pbi.done"), f.tip());
});

test("an interrupted publisher never admits its blocked hook and the worktree can retry", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const base = f.tip();
  f.mark("pbi.hold");
  const running = f.start(pbi);
  await gateReady(f, "pbi", running);
  running.child.kill("SIGKILL");
  f.mark("pbi.release");
  await running.done;
  assert.equal(f.tip(), base);
  await success(f.start(pbi));
});

test("an interruption after the remote update resumes the exact published SHA", async (t) => {
  const f = fixture();
  t.after(() => f.cleanup());
  const pbi = f.branch("pbi");
  const candidate = git(pbi, "rev-parse", "HEAD");
  const base = f.tip();
  serverBarrier(f, "post-receive", candidate);
  const running = f.start(pbi);
  try {
    await until(() => f.marked("server.ready"), "The remote did not update main");
    assert.equal(f.tip(), candidate);
    assert.equal(git(f.primary, "rev-parse", "HEAD"), base);
    assert.equal(existsSync(f.journal(pbi)), true);
    running.child.kill("SIGKILL");
  } finally {
    // Wait for the publisher to die before acknowledging the already applied update.
    await until(() => running.child.signalCode || running.child.exitCode !== null, "Publisher still active");
    f.mark("server.release");
  }
  await running.done;
  f.unmark("pbi.ready");
  const output = await success(f.start(pbi));
  assert.match(output, new RegExp("Publication retrouvee: " + candidate));
  assert.equal(f.marked("pbi.ready"), false);
  assert.equal(git(f.primary, "rev-parse", "HEAD"), candidate);
  assert.equal(existsSync(f.journal(pbi)), false);
});

const baseline = process.env.ASSESS_TEST_PUBLISH_BASE;
const repository = fileURLToPath(new URL("../../../", import.meta.url));

test("existing publisher keeps its lock while a new publisher validates independently", { skip: !baseline }, async (t) => {
  const legacy = git(repository, "show", baseline + ":scripts/publish.ps1");
  const f = fixture({ legacy });
  t.after(() => f.cleanup());
  const old = f.branch("old");
  const next = f.branch("next");
  const base = f.tip();
  f.mark("old.hold");
  const held = f.start(old);
  await gateReady(f, "old", held);
  const updated = f.start(next, { script: join(repository, "scripts/publish.ps1"), extra: ["-Root", next] });
  try {
    await until(() => f.marked("next.done"), "The new hook must finish while the old lock is held");
    assert.equal(f.tip(), base);
  } finally {
    f.mark("old.release");
  }
  await success(held);
  await success(updated);
  assert.equal(f.tip(), git(next, "rev-parse", "HEAD"));
});
test("legacy contention baseline and synthetic lock timings", { skip: !baseline }, async (t) => {
  for (const legacy of [true, false]) {
    const script = legacy
      ? git(repository, "show", baseline + ":scripts/publish.ps1")
          .replace("$lockPath = ", "$measureWait = [Diagnostics.Stopwatch]::StartNew()\n$lockPath = ")
          .replace("try {\n    $entries", "Write-Host \"[PUBLISH] lockWaitMs=$($measureWait.ElapsedMilliseconds)\"\n$hold = [Diagnostics.Stopwatch]::StartNew()\ntry {\n    $entries")
          .replace("$lock.Dispose()", "$lock.Dispose()\n    Write-Host \"[PUBLISH] lockHeldMs=$($hold.ElapsedMilliseconds)\"")
      : undefined;
    const f = fixture({ legacy: script });
    t.after(() => f.cleanup());
    const long = f.branch("long");
    const short = f.branch("short");
    f.mark("long.hold");
    const held = f.start(long);
    await gateReady(f, "long", held);
    const began = performance.now();
    const contender = f.start(short);
    const scheduledRelease = setTimeout(8000).then(() => f.mark("long.release"));
    if (legacy) {
      assert.match((await contender.done).output, /integration est deja active/);
      const longOutput = await success(held);
      await scheduledRelease;
      const shortWaitMs = Math.round(performance.now() - began);
      const shortOutput = await success(f.start(short));
      t.diagnostic(JSON.stringify({ legacy: true, shortWaitMs,
        long: { ...metrics(longOutput), validationMs: Number(f.read("long.duration")) },
        short: { ...metrics(shortOutput), validationMs: Number(f.read("short.duration")) } }));
    } else {
      const result = await success(contender);
      const shortWallMs = Math.round(performance.now() - began);
      await scheduledRelease;
      const validated = await success(held);
      t.diagnostic(JSON.stringify({ legacy: false, shortWallMs, short: metrics(result),
        long: [...validated.matchAll(/validationMs=(\d+)/g)].map(([, value]) => Number(value)),
        longFinal: metrics(validated) }));
    }
  }
});
