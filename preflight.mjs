import {execFileSync} from "node:child_process";
import { defineHarness } from "@future-agi/omega-sdk";
import { createHash } from "node:crypto";
import { readFile, mkdir, appendFile } from "node:fs/promises";

const hash = async (file) => createHash("sha256").update(await readFile(file)).digest("hex");
const harness = await defineHarness({
  name: "dawncheck-acceptance",
  sandbox: "local",
  rootDir: ".omega/checks"
}).start();
try {
  await mkdir("checks", {recursive:true});
  const start = new Date().toISOString();
  const evidence = await harness.runGovernedCommand({
    command: execFileSync(process.platform === "win32" ? "python" : "python3", ["-c","import sys; print(sys.executable)"], {encoding:"utf8"}).trim(),
    args: ["-c", await readFile("benchmark.py", "utf8"), "selftest"],
    label: "test-independent-verifier"
  });
  const record = {
    kind: "verifier-selftest", start, end:new Date().toISOString(),
    status: evidence.receipt.status,
    benchmarkSha256: await hash("benchmark.py")
  };
  await appendFile("checks/preflight.jsonl", JSON.stringify(record)+"\n");
  console.log(record);
  if (record.status !== "passed") process.exitCode=1;
} finally {
  await harness.stop();
}
