import { createConnection } from "node:net";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

function pipeAddress(name) {
  const windows = process.platform === "win32";
  const expected = windows
    ? /^assess-publish-[a-f0-9]{32}$/
    : /^\/tmp\/assess-publish-[a-f0-9]{32}$/;
  if (!expected.test(name)) throw new Error("Canal de publication invalide");
  return windows ? "\\\\.\\pipe\\" + name : name;
}

export function waitForPublication(pipe, validationMs) {
  pipeAddress(pipe);
  console.log("[PUBLISH] validationMs=" + Math.round(validationMs));
  const result = spawnSync(process.execPath, [fileURLToPath(import.meta.url), pipe], {
    stdio: "inherit",
  });
  return result.status ?? 1;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const socket = createConnection(pipeAddress(process.argv[2]));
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
