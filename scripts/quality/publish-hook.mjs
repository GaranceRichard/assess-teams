import { createConnection } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

export function waitForPublication(pipe, validationMs) {
  if (!/^assess-publish-[a-f0-9]{32}$/.test(pipe))
    throw new Error("Canal de publication invalide");
  console.log("[PUBLISH] validationMs=" + Math.round(validationMs));
  const result = spawnSync(process.execPath, [fileURLToPath(import.meta.url), pipe], {
    stdio: "inherit",
  });
  return result.status ?? 1;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const name = process.argv[2];
  const address =
    process.platform === "win32"
      ? "\\\\.\\pipe\\" + name
      : join(tmpdir(), "CoreFxPipe_" + name);
  const socket = createConnection(address);
  let message = "";
  process.exitCode = 1;
  socket.setEncoding("utf8");
  socket.on("data", (chunk) => {
    message += chunk;
    if (!message.includes("\n")) return;
    if (message === "push\n" || message === "push\r\n") process.exitCode = 0;
    socket.destroy();
  });
  socket.on("error", (error) => console.error("[PUBLISH] " + error.message));
}
