/**
 * pnpm editor [--port <port>]
 *
 * Runs the explorer on this machine with editing turned on. Edits made in the
 * page are written to the story YAML files in this repository; commit and push
 * them with git as usual.
 */
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const explorer = fileURLToPath(new URL("../", import.meta.url));
const usage = "Usage: pnpm editor [--port <port>]";

export function parseArguments(args: string[]) {
  let port = 3043;
  for (let index = 0; index < args.length; index++) {
    if (args[index] === "--port" && /^\d+$/.test(args[index + 1] ?? "")) {
      port = Number(args[++index]);
    } else {
      throw new Error(usage);
    }
  }
  return { port };
}

function main() {
  const { port } = parseArguments(
    process.argv.slice(2).filter((arg) => arg !== "--"),
  );
  console.log(`Editing the story files in ${resolve(explorer, "..")}`);
  console.log(
    `Open http://127.0.0.1:${port}. Saving writes to the YAML files; commit and push with git.`,
  );
  const next = createRequire(import.meta.url).resolve("next/dist/bin/next");
  const child = spawn(
    process.execPath,
    [next, "dev", "--hostname", "127.0.0.1", "--port", String(port)],
    {
      cwd: explorer,
      stdio: "inherit",
      env: { ...process.env, STORIES_EDITOR: "1" },
    },
  );
  for (const signal of ["SIGINT", "SIGTERM"] as const)
    process.on(signal, () => child.kill(signal));
  child.on("exit", (code) => process.exit(code ?? 0));
}

if (
  process.argv[1] &&
  resolve(process.argv[1]) === fileURLToPath(import.meta.url)
)
  main();
